---
name: fal-video
description: Generate video with fal.ai — image-to-video and text-to-video (Kling 3.0 Pro and other Kling versions). Use whenever the user asks to animate a still, make a clip/shot/video from an image or prompt, or turn frames into motion (product clips, animated hero frames, short-form shots). The companion to fal-image, which only makes stills. Triggers on: image-to-video, animate this image, make a video, video gen, generate a clip, kling, turn frame into video, animate the frame, motion.
---

# fal-video — video generation via fal.ai

Animate a still image (image-to-video) or generate from a prompt (text-to-video). The `fal-image` skill's script only returns images; this one retrieves the **video** URL. Stdlib-only Python; nothing to install.

**Before sending any fal request, read `references/model-specs.md`** — it holds the verified per-model schemas (field names, enums, quirks) so payloads aren't guessed. The script already encodes the big gotchas, but the spec file is the source of truth and covers new versions.

## Usage

```bash
# Kling 3.0 Pro (default) — animate a still, no native audio
python ~/.claude/skills/fal-video/scripts/falvideo.py \
  --image frame01.png --prompt "slow tense push-in, subtle motion" --out shot01.mp4 --duration 5
```

Then **view the result** (Read the .mp4's first frame or play it) and re-run with a refined motion prompt if iterating. For a batch, loop over (image, prompt) pairs in a shell script and run it in the background — video takes minutes per shot.

## Options
| flag | meaning |
|---|---|
| `--image` | source still for image-to-video (omit for text-to-video) |
| `--prompt` | (required) motion / camera / scene description |
| `--out` | output path (default `shot.mp4`) |
| `--model` | alias (below) or raw `fal-ai/...` id (default `kling-pro`) |
| `--duration` | string enum, model-dependent (Kling v3: `"3"`–`"15"`, default `"5"`) |
| `--audio` | allow native audio (**default OFF** — assumes you lay your own dialogue/score) |
| `--aspect` | only sent if given; **Kling image-to-video rejects it** (inherits aspect from the image) |
| `--image-field` | override the image param name (auto: `start_image_url` for v3, `image_url` for v2.x) |
| `--cfg` | cfg_scale (prompt adherence; default model-decided) |
| `--negative` | negative prompt |

## Model aliases (`--model`)
| alias | fal id |
|---|---|
| `kling-pro` *(default)* | `fal-ai/kling-video/v3/pro/image-to-video` — **Kling 3.0 Pro** |
| `kling-turbo` | `fal-ai/kling-video/v3/turbo/pro/image-to-video` |
| `kling-4k` | `fal-ai/kling-video/v3/4k/image-to-video` |
| `kling-2.6` | `fal-ai/kling-video/v2.6/pro/image-to-video` |
| `kling-2.5` | `fal-ai/kling-video/v2.5-turbo/pro/image-to-video` |

## Model quirks (learned the hard way — encoded in the script)
- **Kling v3 requires `start_image_url`, NOT `image_url`** — wrong field → HTTP 500. The script auto-picks per version.
- **`aspect_ratio` is a text-to-video field** — sending it to Kling image-to-video → HTTP 500. Not sent unless `--aspect` is given.
- **`generate_audio` defaults `true`** on fal — the script defaults it **off**; pass `--audio` to enable.
- **`duration` is a string enum**, not an int.
- Response video lives at `response.video.url` (the script also handles `videos[]` and bare `url`).

## Auth
Same fal.ai key as fal-image: `$FAL_KEY` → `~/.config/fal/key` → `~/.claude/skills/fal-image/.env`.
Get a key at https://fal.ai/dashboard/keys.

## Notes
- Pairs with **fal-image** (stills) in a still→motion pipeline: gpt-image-2 → hero frames → fal-video (Kling) → assemble with ffmpeg.
- Verified against the fal API pages on 2026-07-22; if a call starts failing, re-check the model's `/api` page and update `references/model-specs.md`.
