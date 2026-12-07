"""Free CC0 assets from Poly Haven (HDRIs, PBR textures, props). Cached in ~/.cache/videos-assets, never committed.
   python assets.py search tex roof | search model lamp | search hdri sunset      -> ids
   python assets.py get tex clay_roof_tiles_02 [2k] | get hdri aarfontein_dusk [2k] | get model Lantern_01 [1k]
Credit: Poly Haven (CC0, no credit required, but we list ids in projects/<id>/image-credits.md)."""
import json, os, sys, urllib.request, hashlib
UA = {"User-Agent": "videos-project/1.0"}; CACHE = os.path.expanduser("~/.cache/videos-assets"); API = "https://api.polyhaven.com"
def _j(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
def _dl(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True); tmp = dest + ".part"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r, open(tmp, "wb") as f:
        while (b := r.read(1 << 20)): f.write(b)
    os.replace(tmp, dest); return dest
def search(kind, word):
    d = _j(f"{API}/assets?t={ {'tex': 'textures', 'model': 'models', 'hdri': 'hdris'}[kind] }")
    return [k for k, v in sorted(d.items()) if word.lower() in (k + " " + " ".join(v.get("tags", [])) + " " + " ".join(v.get("categories", []))).lower()]
def tex(id, res="2k"):
    f = _j(f"{API}/files/{id}"); out = {}
    for key, name in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough"), ("AO", "ao")):
        if key in f and res in f[key]: u = (f[key][res].get("jpg") or f[key][res].get("png"))["url"]; out[name] = _dl(u, os.path.join(CACHE, "tex", id, res, name + os.path.splitext(u)[1]))
    return out
def hdri(id, res="2k"): f = _j(f"{API}/files/{id}"); u = f["hdri"][res]["hdr"]["url"]; return _dl(u, os.path.join(CACHE, "hdri", id + "_" + res + ".hdr"))
def model(id, res="1k"):
    b = _j(f"{API}/files/{id}")["blend"][res]["blend"]; base = os.path.join(CACHE, "model", id, res); main = _dl(b["url"], os.path.join(base, os.path.basename(b["url"])))
    for rel, v in b.get("include", {}).items(): _dl(v["url"], os.path.join(base, rel))
    return main
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "search": print(" ".join(search(sys.argv[2], sys.argv[3])[:40]))
    else: print({"tex": tex, "hdri": hdri, "model": model}[sys.argv[2]](*sys.argv[3:]))
