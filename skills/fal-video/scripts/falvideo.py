#!/usr/bin/env python3
"""
falvideo.py — image-to-video (and text-to-video) via fal.ai. Stdlib only.

Companion to the fal-image skill: that script only handles IMAGE models
(reads res["images"]); video models return a video URL, handled here.

  # Kling 3.0 Pro (default) — image-to-video
  python falvideo.py --image start.png --prompt "slow push in, subtle motion" --out shot.mp4

  # pick a model by alias or raw fal id, set duration / audio
  python falvideo.py --model kling-2.5 --image a.png --prompt "..." --duration 10 --out s.mp4
  python falvideo.py --model fal-ai/kling-video/v3/pro/image-to-video --image a.png --prompt "..."

Key resolution (first found wins): $FAL_KEY · ~/.config/fal/key · ~/.claude/skills/fal-image/.env
Verified model schemas: ../references/model-specs.md

Model aliases (--model):
  kling-pro   (default)  fal-ai/kling-video/v3/pro/image-to-video      · Kling 3.0 Pro
  kling-turbo            fal-ai/kling-video/v3/turbo/pro/image-to-video · Kling 3.0 Turbo Pro
  kling-4k               fal-ai/kling-video/v3/4k/image-to-video        · Kling 3.0 4K
  kling-2.6             fal-ai/kling-video/v2.6/pro/image-to-video     · Kling 2.6 Pro
  kling-2.5             fal-ai/kling-video/v2.5-turbo/pro/image-to-video · Kling 2.5 Turbo Pro
Any raw fal model id also works: --model fal-ai/....
"""
import argparse, base64, json, os, pathlib, sys, time, urllib.request, urllib.error

ALIASES = {
    "kling-pro":   "fal-ai/kling-video/v3/pro/image-to-video",
    "kling-turbo": "fal-ai/kling-video/v3/turbo/pro/image-to-video",
    "kling-4k":    "fal-ai/kling-video/v3/4k/image-to-video",
    "kling-2.6":   "fal-ai/kling-video/v2.6/pro/image-to-video",
    "kling-2.5":   "fal-ai/kling-video/v2.5-turbo/pro/image-to-video",
}

def fal_key():
    if os.environ.get("FAL_KEY"):
        return os.environ["FAL_KEY"].strip()
    for p in (pathlib.Path.home() / ".config/fal/key",
              pathlib.Path.home() / ".claude/skills/fal-image/.env"):
        if p.exists():
            txt = p.read_text().strip()
            m = [l for l in txt.splitlines() if "FAL_KEY" in l]
            if m: return m[0].split("=", 1)[1].strip().strip('"').strip("'")
            if txt and "=" not in txt: return txt
    sys.exit("No FAL key. Set $FAL_KEY or ~/.config/fal/key")

def data_uri(path):
    p = pathlib.Path(path)
    ext = {".jpg":"jpeg",".jpeg":"jpeg",".webp":"webp"}.get(p.suffix.lower(),"png")
    return f"data:image/{ext};base64," + base64.b64encode(p.read_bytes()).decode()

def req(url, key, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(url, data=data,
        headers={"Authorization": f"Key {key}", "Content-Type": "application/json"},
        method="POST" if payload is not None else "GET")
    return json.load(urllib.request.urlopen(r, timeout=600))

def find_video_url(obj):
    # shapes vary: {"video":{"url":..}} · {"videos":[{"url":..}]} · {"url":"..mp4"}
    if isinstance(obj, dict):
        v = obj.get("video")
        if isinstance(v, dict) and v.get("url"): return v["url"]
        if obj.get("videos"): return obj["videos"][0].get("url")
        u = obj.get("url", "")
        if isinstance(u, str) and u.endswith((".mp4", ".webm")): return u
        for val in obj.values():
            got = find_video_url(val)
            if got: return got
    if isinstance(obj, list):
        for val in obj:
            got = find_video_url(val)
            if got: return got
    return None

def image_field_for(model):
    # Kling v3 requires start_image_url; v2.x uses image_url. Override with --image-field.
    return "start_image_url" if "/v3/" in model else "image_url"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", help="source still for image-to-video (omit for text-to-video)")
    ap.add_argument("--prompt", required=True, help="motion / camera / scene description")
    ap.add_argument("--out", default="shot.mp4")
    ap.add_argument("--model", default="kling-pro", help="alias or raw fal id")
    ap.add_argument("--duration", default="5", help="string enum, model-dependent (Kling v3: '3'..'15')")
    ap.add_argument("--audio", action="store_true", help="allow native audio (default OFF; assumes you supply your own audio)")
    ap.add_argument("--aspect", default=None, help="only sent if given; rejected by Kling image-to-video")
    ap.add_argument("--image-field", default=None, help="override the image param name")
    ap.add_argument("--negative", default="blur, distort, low quality, warping, morphing, extra fingers")
    ap.add_argument("--cfg", type=float, default=None)
    a = ap.parse_args()
    key = fal_key()
    model = ALIASES.get(a.model, a.model)

    payload = {
        "prompt": a.prompt,
        "duration": str(a.duration),
        "generate_audio": bool(a.audio),
        "negative_prompt": a.negative,
    }
    if a.cfg is not None:
        payload["cfg_scale"] = a.cfg
    if a.image:
        field = a.image_field or image_field_for(model)
        payload[field] = data_uri(a.image)
    # aspect_ratio is a text-to-video field; Kling image-to-video 500s on it. Only send if asked.
    if a.aspect:
        payload["aspect_ratio"] = a.aspect

    sub = req(f"https://queue.fal.run/{model}", key, payload)
    res = sub
    if not find_video_url(sub):
        for _ in range(600):
            st = req(sub["status_url"], key)
            s = st.get("status")
            if s == "COMPLETED": break
            if s in ("FAILED", "ERROR"): sys.exit(f"generation failed: {json.dumps(st)[:600]}")
            time.sleep(3)
        else:
            sys.exit("timed out")
        res = req(sub["response_url"], key)
    url = find_video_url(res)
    if not url:
        sys.exit(f"no video url in response: {json.dumps(res)[:600]}")
    dest = pathlib.Path(a.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(url, dest)
    print(f"✓ {dest}  ({dest.stat().st_size//1024} KB)  <- {url}")

if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        sys.exit(f"fal.ai HTTP {e.code}: {e.read().decode()[:700]}")
