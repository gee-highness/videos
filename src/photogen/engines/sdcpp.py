"""sd.cpp engine: runs "GPU-class" models on CPU/Vulkan through quantized GGUF weights.

  klein  : FLUX.2 klein 4B. Takes REFERENCE IMAGES, so saved faces, the pose photo, the location
           photo and the outfit photo all go in as references. No face-swap hack, no ControlNet.
  zimage : Z-Image-Turbo. Maximum photorealism from text only (cannot take face references).

Needs the `sd-cli` binary (AUR: stable-diffusion.cpp-vulkan-bin). Works from a subprocess, so a
crash or out-of-memory kill never takes the web app down, and Cancel is a clean terminate.

STATUS: written from the upstream docs; NOT yet run on this machine (binary not installed).
`photogen doctor` checks every flag used here against `sd-cli --help`."""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from PIL import Image

from .. import config, models, placement, refs
from ..library import Library
from ..spec import Spec, assemble_prompt, draft_size
from .base import Cancelled, JobContext

RECIPES = {
    "klein": {"label": "FLUX.2 klein 4B", "diffusion": ("klein", "*.gguf"), "llm": ("klein_llm", "*.gguf"), "vae": ("klein_vae", "flux2-vae.safetensors"),
              "steps": 4, "cfg": 1.0, "refs": True},
    "zimage": {"label": "Z-Image-Turbo", "diffusion": ("zimage", "*.gguf"), "llm": ("zimage_llm", "*.gguf"), "vae": ("zimage_vae", "ae.safetensors"),
               "steps": 8, "cfg": 1.0, "refs": False},
}
REF_MAX = {"face": 384, "pose": 448, "location": 448, "outfit": 384}   # keep reference token cost bounded
_help_cache: str | None = None


def binary() -> str | None:
    return shutil.which("sd-cli") or shutil.which("sd")


def cli_help() -> str:
    global _help_cache
    if _help_cache is None:
        try:
            r = subprocess.run([binary() or "sd-cli", "--help"], capture_output=True, text=True, timeout=30)
            _help_cache = (r.stdout or "") + (r.stderr or "")
        except Exception:
            _help_cache = ""
    return _help_cache


def supports(flag: str) -> bool:
    return flag in cli_help()


def pick_model(spec: Spec) -> str:
    """Which sd.cpp recipe renders this spec."""
    if spec.model in RECIPES:
        return spec.model
    return "klein" if (spec.characters or any(r.role for r in spec.refs)) else ("zimage" if recipe_ready("zimage")[0] else "klein")


def recipe_files(name: str) -> dict[str, Path | None]:
    r = RECIPES[name]
    return {k: models.find(*r[k]) for k in ("diffusion", "llm", "vae")}


def recipe_ready(name: str) -> tuple[bool, str]:
    miss = [k for k, v in recipe_files(name).items() if v is None]
    return (not miss, f"missing model files: {', '.join(miss)} (run: photogen models install --group {name})" if miss else "ready")


def instruction_prompt(spec: Spec, profiles: dict, ref_notes: list[str]) -> str:
    """Natural-language instruction for reference-image models: says what each numbered image is."""
    p = spec.prompt
    if p.override.strip():
        return p.override.strip()
    scene = ", ".join(x.strip().strip(",") for x in (p.camera, p.subject, p.scene, p.lighting, p.extra) if x and x.strip())
    notes = " ".join(ref_notes)
    return f"A photorealistic photograph. {scene}. {notes} Natural skin texture, realistic lighting, sharp focus.".replace("..", ".").strip()


class SDCpp:
    name = "sdcpp"
    label = "FLUX.2 / Z-Image via sd.cpp (CPU or Vulkan)"
    capabilities = {"pose", "faceid", "location_inspiration", "location_exact", "outfit", "video"}

    def available(self) -> tuple[bool, str]:
        if not binary():
            return False, "sd-cli not installed (run: yay -S stable-diffusion.cpp-vulkan-bin)"
        for name in RECIPES:
            if recipe_ready(name)[0]:
                return True, f"{name} ready"
        return False, recipe_ready("klein")[1]

    # ------------------------------------------------------------------------------------
    def build_refs(self, spec: Spec, draft: bool, tmp: Path) -> tuple[list[Path], list[str]]:
        """Reference images + the sentences that tell the model what each one is."""
        lib = Library()
        scale = 0.7 if draft else 1.0
        paths: list[Path] = []
        notes: list[str] = []

        def add(img: Image.Image, kind: str) -> int:
            img = img.convert("RGB")
            img.thumbnail((int(REF_MAX[kind] * scale),) * 2, Image.LANCZOS)
            p = tmp / f"ref{len(paths) + 1}.png"
            img.save(p)
            paths.append(p)
            return len(paths)

        order = sorted(enumerate(spec.characters), key=lambda t: t[1].pose_slot if t[1].pose_slot is not None else t[0])
        many = len(order) > 1
        words = ["first", "second", "third", "fourth"]
        for k, (_, c) in enumerate(order):
            try:
                prof = lib.get(c.slug)
            except KeyError:
                continue
            best = sorted(prof["faces"], key=lambda f: -f["quality"])[:1]
            if not best:
                continue
            n = add(Image.open(config.CHARS / c.slug / "faces" / best[0]["file"]), "face")
            who = (prof["tags"].get("gender") or "person")
            pos = f" ({words[k]} from the left)" if many else ""
            notes.append(f"The {who}{pos} is the exact same person as in image {n}: keep their face, identity and likeness identical to image {n}.")
        for r in spec.refs:
            if not r.role or not refs.exists(r.id):
                continue
            img = Image.open(refs.image_path(r.id))
            if r.mirror:
                img = img.transpose(Image.FLIP_LEFT_RIGHT)
            if r.role == "pose":
                notes.append(f"Copy the exact body pose and arrangement of the people in image {add(img, 'pose')}.")
            elif r.role in ("location_inspiration", "location_exact", "location_layout"):
                verb = "Place them in the exact location shown in" if r.role != "location_inspiration" else "Set the scene in a place similar to"
                where = f" They are {placement.box_phrase(r.box)}." if (r.role == "location_exact" and r.box) else ""
                notes.append(f"{verb} image {add(img, 'location')}.{where}")
            elif r.role == "outfit":
                notes.append(f"They wear the outfit shown in image {add(img, 'outfit')}.")
        return paths, notes

    def command(self, name: str, spec: Spec, mode: str, out: Path, ref_paths: list[Path], prompt: str, seed: int, w: int, h: int) -> list[str]:
        r, f = RECIPES[name], recipe_files(name)
        settings = config.load_settings()
        draft = mode == "draft"
        cmd = [binary(), "--diffusion-model", str(f["diffusion"]), "--llm", str(f["llm"]), "--vae", str(f["vae"]),
               "-p", prompt, "--cfg-scale", str(r["cfg"]), "--steps", str(3 if (draft and name == "klein") else r["steps"]),
               "-W", str(w), "-H", str(h), "--seed", str(seed), "-o", str(out), "-t", str(int(settings["threads"])), "-v"]
        for rp in ref_paths:
            cmd += ["-r", str(rp)]
        for flag in ("--offload-to-cpu", "--diffusion-fa", "--vae-tiling"):     # memory savers: use whichever this build knows
            if supports(flag):
                cmd.append(flag)
        return cmd

    def render(self, spec: dict, mode: str, ctx: JobContext) -> list[tuple[Image.Image, float]]:
        ok, why = self.available()
        if not ok:
            raise RuntimeError(f"sd.cpp engine unavailable: {why}")
        s = Spec.model_validate(spec)
        name = pick_model(s)
        ready, why = recipe_ready(name)
        if not ready:
            raise RuntimeError(why)
        draft = mode == "draft"
        w, h = draft_size(s.output.width, s.output.height) if draft else (s.output.width, s.output.height)
        profiles = Library().profiles()
        results = []
        for n in range(s.output.count):
            ctx.check()
            t0 = time.time()
            with tempfile.TemporaryDirectory(prefix="pg-sdcpp-") as td:
                tmp = Path(td)
                ctx.stage("Preparing faces", f"image {n + 1}/{s.output.count}")
                ref_paths, notes = self.build_refs(s, draft, tmp) if RECIPES[name]["refs"] else ([], [])
                prompt = instruction_prompt(s, profiles, notes) if RECIPES[name]["refs"] else assemble_prompt(s, profiles)
                out = tmp / "out.png"
                cmd = self.command(name, s, mode, out, ref_paths, prompt, s.sampling.seed + n, w, h)
                ctx.stage("Loading models", f"{RECIPES[name]['label']}: {len(ref_paths)} reference image(s)")
                self._run(cmd, ctx, out)
                ctx.stage("Decoding")
                if not out.exists():                       # some builds add a suffix: take the newest non-reference PNG
                    cand = [p for p in tmp.glob("*.png") if not p.name.startswith("ref")]
                    if cand:
                        out = max(cand, key=lambda p: p.stat().st_mtime)
                img = Image.open(out).convert("RGB")
                img.load()
                for r in s.refs:                           # exact place: keep the real location photo outside the box
                    if r.role == "location_exact" and r.box and refs.exists(r.id):
                        img = placement.composite_into_location(img, Image.open(refs.image_path(r.id)), r.box)
                        break
            ctx.stage("Saving")
            results.append((img, time.time() - t0))
        return results

    def _run(self, cmd: list[str], ctx: JobContext, out: Path) -> None:
        """Run sd-cli, translate its progress output into UI progress, honour Cancel."""
        log = Path(tempfile.gettempdir()) / "photogen-sdcpp.log"
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        tail: list[str] = []
        sampling = False
        try:
            assert proc.stdout
            for line in proc.stdout:
                tail = (tail + [line.rstrip()])[-40:]
                m = re.search(r"(\d+)\s*/\s*(\d+)\s*-\s*[\d.]+\s*(?:s/it|it/s)", line)
                if m:
                    if not sampling:
                        ctx.stage("Sampling")
                        sampling = True
                    ctx.progress(int(m.group(1)), int(m.group(2)), None)
                elif "decoding" in line.lower():
                    ctx.stage("Decoding")
                ctx.check()
        except Cancelled:
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()
            raise
        code = proc.wait()
        log.write_text("\n".join(tail))
        if code != 0 or not (out.exists() or list(out.parent.glob("out*.png"))):
            hint = " (out of memory? close other apps, use a smaller size, or add swap)" if code in (-9, 137) else ""
            raise RuntimeError(f"sd-cli failed with exit code {code}{hint}. Last output:\n" + "\n".join(tail[-8:]))
