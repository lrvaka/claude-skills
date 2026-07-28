#!/usr/bin/env python3
"""
falgen.py — generate or edit images via fal.ai. Stdlib only.

Key resolution (first found wins):
  $FAL_KEY  ·  ~/.config/fal/key  ·  ~/.claude/skills/fal-image/.env (FAL_KEY=...)

Text-to-image:
  python falgen.py --prompt "a red fox in a snowy forest" --out fox.webp
  python falgen.py --prompt "..." --model flux-pro --size 1216x640
  python falgen.py --prompt "..." --size square_hd --n 2 --out img.webp

Image edit / reference (keeps a subject or restyles a source image):
  python falgen.py --prompt "put this character on a beach" --model firered --ref hero.png --out out.webp
  python falgen.py --prompt "make it watercolor" --model nano-banana --ref a.png --ref b.png --out out.webp

Model aliases (‑‑model):
  flux (default)  fal-ai/flux-2/klein/9b        · fast text-to-image
  flux-pro        fal-ai/flux-pro/v1.1          · higher-quality text-to-image
  recraft         fal-ai/recraft-v3             · vector / brand illustration
  firered         fal-ai/firered-image-edit     · image edit (needs --ref)
  nano-banana     fal-ai/nano-banana/edit       · Gemini image edit (needs --ref)
Any raw fal model id also works: --model fal-ai/....
"""
import argparse, base64, json, os, pathlib, sys, time, urllib.request, urllib.error

ALIASES = {
    "flux": "fal-ai/flux-2/klein/9b",
    "flux-dev": "fal-ai/flux/dev",
    "flux-pro": "fal-ai/flux-pro/v1.1",
    "seedream": "fal-ai/bytedance/seedream/v4/text-to-image",  # great cheap prompt adherence
    "qwen": "fal-ai/qwen-image",
    "recraft": "fal-ai/recraft-v3",
    "firered": "fal-ai/firered-image-edit",
    "nano-banana": "fal-ai/nano-banana/edit",
}
EDIT_MODELS = {"fal-ai/firered-image-edit", "fal-ai/nano-banana/edit"}

def fal_key():
    if os.environ.get("FAL_KEY"):
        return os.environ["FAL_KEY"].strip()
    for p in (pathlib.Path.home() / ".config/fal/key",
              pathlib.Path(__file__).resolve().parent.parent / ".env"):
        if p.exists():
            txt = p.read_text().strip()
            m = [l for l in txt.splitlines() if "FAL_KEY" in l]
            if m:
                return m[0].split("=", 1)[1].strip().strip('"').strip("'")
            if txt and "=" not in txt:
                return txt  # bare key file
    sys.exit("No FAL key. Set $FAL_KEY, or put it in ~/.config/fal/key")

def data_uri(path):
    p = pathlib.Path(path)
    ext = {".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}.get(p.suffix.lower(), "png")
    return f"data:image/{ext};base64," + base64.b64encode(p.read_bytes()).decode()

def req(url, key, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(url, data=data,
        headers={"Authorization": f"Key {key}", "Content-Type": "application/json"},
        method="POST" if payload is not None else "GET")
    return json.load(urllib.request.urlopen(r, timeout=300))

def size_arg(s):
    if not s: return None
    if "x" in s:
        w, h = s.lower().split("x"); return {"width": int(w), "height": int(h)}
    return s  # named size, e.g. landscape_16_9 / square_hd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", default="fal-image.webp")
    ap.add_argument("--model", default="flux")
    ap.add_argument("--size", default="1216x640", help="WxH or a fal named size")
    ap.add_argument("--ref", action="append", default=[], help="reference image (repeatable; for edit models)")
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--seed", type=int)
    a = ap.parse_args()
    key = fal_key()
    model = ALIASES.get(a.model, a.model)
    is_edit = model in EDIT_MODELS or a.ref

    # firered/nano-banana edit models only accept jpeg/png; flux-pro also rejects
    # webp. Honor the requested extension so those models get a format they accept.
    _suf = pathlib.Path(a.out).suffix.lower()
    _ext_fmt = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}.get(_suf, "webp")
    out_fmt = "png" if model in EDIT_MODELS else _ext_fmt
    payload = {"prompt": a.prompt, "num_images": a.n, "output_format": out_fmt}
    if a.seed is not None:
        payload["seed"] = a.seed
    if a.ref:
        payload["image_urls"] = [data_uri(r) for r in a.ref]
    # firered/nano-banana size to the reference and reject image_size; every other
    # model (incl. gpt-image-2/edit, which accepts image_size incl. portrait_16_9)
    # takes it. So send size unless it's one of those two ref-sized edit models.
    if model not in EDIT_MODELS:
        sz = size_arg(a.size)
        if sz: payload["image_size"] = sz

    sub = req(f"https://queue.fal.run/{model}", key, payload)
    res = sub
    if "images" not in sub:
        for _ in range(300):
            st = req(sub["status_url"], key)
            s = st.get("status")
            if s == "COMPLETED": break
            if s in ("FAILED", "ERROR"): sys.exit(f"generation failed: {json.dumps(st)[:400]}")
            time.sleep(2)
        else:
            sys.exit("timed out")
        res = req(sub["response_url"], key)

    outs = []
    base = pathlib.Path(a.out)
    for i, im in enumerate(res["images"]):
        dest = base if a.n == 1 else base.with_stem(f"{base.stem}-{i+1}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(im["url"], dest)
        outs.append(dest)
        print(f"✓ {dest}  ({dest.stat().st_size//1024} KB, seed={res.get('seed')})")
    return outs

if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        sys.exit(f"fal.ai HTTP {e.code}: {e.read().decode()[:500]}")
