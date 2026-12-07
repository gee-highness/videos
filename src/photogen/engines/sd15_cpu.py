"""Real engine: Realistic Vision (SD1.5) on CPU with OpenPose ControlNet, optional FaceID,
inswapper identity lock and face restore. Heavy imports are lazy so the rest of the app runs
without any ML packages.

STATUS: written against the diffusers/insightface APIs but NOT yet executed on this machine
(packages not installed at the time of writing). Phase 0 of PLAN.md validates and tunes it."""
from __future__ import annotations

import gc
import time
from types import SimpleNamespace

import numpy as np
from PIL import Image

from .. import config, refs
from ..library import Library
from ..spec import Spec, assemble_prompt, draft_size
from .base import Cancelled, JobContext


def _missing_modules() -> list[str]:
    import importlib.util as iu
    need = ["torch", "diffusers", "transformers", "safetensors", "accelerate", "insightface", "onnxruntime"]
    return [m for m in need if iu.find_spec(m) is None]


class SD15CPU:
    name = "sd15_cpu"
    label = "Diffusers SD 1.5 (CPU, needs torch)"
    capabilities = {"pose", "faceid", "location_inspiration", "outfit"}

    def available(self) -> tuple[bool, str]:
        miss = _missing_modules()
        if miss:
            return False, "missing Python packages: " + ", ".join(miss)
        for d in ("realistic_vision", "sd15_config", "controlnet_openpose", "vae"):
            if not (config.MODELS / d).exists():
                return False, f"model folder models/{d} missing (run: photogen models install --phase 1)"
        return True, "ready"

    # ------------------------------------------------------------------------------------
    def render(self, spec: dict, mode: str, ctx: JobContext) -> list[tuple[Image.Image, float]]:
        ok, why = self.available()
        if not ok:
            raise RuntimeError(f"Real engine unavailable: {why}")
        config.go_offline()
        import torch

        s = Spec.model_validate(spec)
        settings = config.load_settings()
        torch.set_num_threads(int(settings["threads"]))
        dtype = torch.bfloat16 if settings["dtype"] == "bf16" else torch.float32
        lib = Library()
        profiles = lib.profiles()
        draft = mode == "draft"
        w, h = draft_size(s.output.width, s.output.height) if draft else (s.output.width, s.output.height)
        fast = (not draft) and s.sampling.fast
        lcm = draft or fast
        steps = 6 if draft else 8 if fast else s.sampling.steps

        # --- 1. faces: identity embeddings come from the library (no model needed here)
        ctx.stage("Preparing faces")
        cents = {c.slug: lib.centroid(c.slug) for c in s.characters if c.slug in profiles}
        pose_ref = next((r for r in s.refs if r.role == "pose" and refs.exists(r.id)), None)
        control = None
        if pose_ref:
            control = self._pose_control(pose_ref, w, h)
        prompt = assemble_prompt(s, profiles)

        # --- 2. load pipeline (UNet + ControlNet + text + VAE) -----------------------------
        ctx.stage("Loading models")
        pipe = self._load_pipeline(dtype, control is not None, lcm, s)
        use_faceid = (not lcm) and len(cents) == 1 and (config.MODELS / "ip_adapter_faceid").exists()
        faceid_embeds = None
        if use_faceid:
            try:
                pipe.load_ip_adapter(str(config.MODELS / "ip_adapter_faceid"), subfolder=None,
                                     weight_name="ip-adapter-faceid_sd15.bin", image_encoder_folder=None)
                pipe.set_ip_adapter_scale(float(s.characters[0].identity_strength))
                ref = torch.from_numpy(next(iter(cents.values()))).unsqueeze(0).unsqueeze(0)    # (1,1,512)
                ref = ref.unsqueeze(0)                                                          # (1,1,1,512)
                faceid_embeds = torch.cat([torch.zeros_like(ref), ref]).to(dtype=dtype)
            except Exception:
                use_faceid = False        # identity lock (post) still applies

        tiny = self._load_taesd(dtype)
        results = []
        for n in range(s.output.count):
            ctx.check()
            t0 = time.time()
            ctx.stage("Sampling", f"image {n + 1}/{s.output.count}")
            gen = torch.Generator("cpu").manual_seed(s.sampling.seed + n)

            def on_step(p, i, t, kw, _n=n):
                preview = None
                if i % 2 == 1:
                    try:
                        with torch.no_grad():
                            lat = kw["latents"].to(dtype)
                            px = tiny.decode(lat / tiny.config.scaling_factor).sample if tiny else None
                        if px is not None:
                            arr = ((px[0].float().clamp(-1, 1) + 1) * 127.5).permute(1, 2, 0).byte().numpy()
                            preview = Image.fromarray(arr)
                    except Exception:
                        preview = None
                ctx.progress(i + 1, steps, preview)
                return kw

            kwargs = dict(prompt=prompt, negative_prompt=s.prompt.negative, width=w, height=h,
                          num_inference_steps=steps, guidance_scale=1.5 if lcm else s.sampling.cfg,
                          generator=gen, callback_on_step_end=on_step)
            if control is not None:
                kwargs["image"] = control
                pr = next((r for r in s.refs if r.role == "pose"), None)
                kwargs["controlnet_conditioning_scale"] = float(pr.strength if pr else 0.9)
            if faceid_embeds is not None:
                kwargs["ip_adapter_image_embeds"] = [faceid_embeds]
            with torch.inference_mode():
                image = pipe(**kwargs).images[0]
            ctx.stage("Decoding")

            if not draft:
                image = self._identity_lock(image, s, cents, ctx)
                image = self._restore(image, s, ctx)
            ctx.stage("Saving")
            results.append((image, time.time() - t0))

        del pipe, tiny
        gc.collect()
        return results

    # ------------------------------------------------------------------------------------
    def _pose_control(self, pose_ref, w: int, h: int) -> Image.Image:
        """Skeleton image from the reference photo (cached). Needs `controlnet_aux`; if it is not
        installed, fall back to the schematic skeleton using the user-entered person count."""
        cached = config.REFS / f"{pose_ref.id}.pose.png"
        if not cached.exists():
            try:
                from controlnet_aux import OpenposeDetector
                det = OpenposeDetector.from_pretrained(str(config.MODELS / "annotators"))
                src = Image.open(refs.image_path(pose_ref.id)).convert("RGB")
                det(src, hand_and_face=False).save(cached)
                del det
                gc.collect()
            except Exception:
                return refs.skeleton(refs.get(pose_ref.id)["people"] or 1, w, h, pose_ref.mirror)
        return refs.pose_image(pose_ref.id, w, h, pose_ref.mirror)

    def _load_pipeline(self, dtype, with_control: bool, lcm: bool, s: Spec):
        import torch
        from diffusers import (AutoencoderKL, ControlNetModel, DPMSolverMultistepScheduler, EulerAncestralDiscreteScheduler,
                               DDIMScheduler, LCMScheduler, StableDiffusionControlNetPipeline, StableDiffusionPipeline)
        ckpt = str(config.MODELS / "realistic_vision" / "Realistic_Vision_V6.0_NV_B1_fp16.safetensors")
        vae = AutoencoderKL.from_pretrained(str(config.MODELS / "vae"), torch_dtype=dtype, local_files_only=True)
        common = dict(config=str(config.MODELS / "sd15_config"), vae=vae, torch_dtype=dtype, safety_checker=None,
                      requires_safety_checker=False, local_files_only=True)
        if with_control:
            cn = ControlNetModel.from_pretrained(str(config.MODELS / "controlnet_openpose"), torch_dtype=dtype,
                                                 local_files_only=True, variant="fp16" if dtype == torch.bfloat16 else None)
            pipe = StableDiffusionControlNetPipeline.from_single_file(ckpt, controlnet=cn, **common)
        else:
            pipe = StableDiffusionPipeline.from_single_file(ckpt, **common)
        if lcm and (config.MODELS / "lcm_lora").exists():
            pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
            pipe.load_lora_weights(str(config.MODELS / "lcm_lora"))
        elif s.sampling.sampler == "euler_a":
            pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
        elif s.sampling.sampler == "ddim":
            pipe.scheduler = DDIMScheduler.from_config(pipe.scheduler.config)
        else:
            pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
        pipe.enable_attention_slicing()
        pipe.set_progress_bar_config(disable=True)
        return pipe

    def _load_taesd(self, dtype):
        try:
            from diffusers import AutoencoderTiny
            return AutoencoderTiny.from_pretrained(str(config.MODELS / "taesd"), torch_dtype=dtype, local_files_only=True)
        except Exception:
            return None

    # ------------------------------------------------------------------------------------
    def _identity_lock(self, image: Image.Image, s: Spec, cents: dict, ctx: JobContext) -> Image.Image:
        """Swap every detected face with its character's identity (inswapper). Faces are matched to
        characters left-to-right by pose_slot (or listing order)."""
        if not (s.post.identity_lock and cents):
            return image
        ctx.stage("Identity lock")
        model = config.MODELS / "inswapper" / "inswapper_128.onnx"
        if not model.exists():
            ctx.stage("Identity lock", "inswapper model not installed, skipped")
            return image
        import insightface
        from insightface.app import FaceAnalysis
        app = FaceAnalysis(name="buffalo_l", root=str(config.MODELS / "insightface"),
                           providers=["CPUExecutionProvider"], allowed_modules=["detection", "recognition"])
        app.prepare(ctx_id=-1, det_size=(640, 640))
        swapper = insightface.model_zoo.get_model(str(model), providers=["CPUExecutionProvider"])
        bgr = np.asarray(image.convert("RGB"))[:, :, ::-1].copy()
        faces = sorted(app.get(bgr), key=lambda f: f.bbox[0])
        order = sorted(s.characters, key=lambda c: (c.pose_slot if c.pose_slot is not None else 99))
        order = [c for c in order if c.slug in cents]
        if len(order) == 1 and len(faces) > 1:
            faces = [max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))]
        for face, ch in zip(faces, order):
            src = SimpleNamespace(normed_embedding=cents[ch.slug])
            bgr = swapper.get(bgr, face, src, paste_back=True)
        del swapper, app
        gc.collect()
        return Image.fromarray(bgr[:, :, ::-1])

    def _restore(self, image: Image.Image, s: Spec, ctx: JobContext) -> Image.Image:
        if s.post.face_restore == "none":
            return image
        ctx.stage("Face restore")
        weights = config.MODELS / "gfpgan" / "GFPGANv1.4.pth"
        try:
            from gfpgan import GFPGANer
        except ImportError:
            ctx.stage("Face restore", "gfpgan package not installed, skipped")
            return image
        if not weights.exists():
            return image
        r = GFPGANer(model_path=str(weights), upscale=1, arch="clean", channel_multiplier=2, bg_upsampler=None)
        _, _, out = r.enhance(np.asarray(image.convert("RGB"))[:, :, ::-1], has_aligned=False, only_center_face=False,
                              paste_back=True, weight=float(s.post.restore_fidelity))
        del r
        gc.collect()
        return Image.fromarray(out[:, :, ::-1])
