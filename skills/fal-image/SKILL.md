---
name: fal-image
description: Generate or edit images with fal.ai (FLUX, Recraft, firered/nano-banana image-edit). Use whenever the user asks to generate, create, make, or edit/restyle an image — hero/OG images, illustrations, icons, concept art, product shots, or transforming a source/reference image. Supports text-to-image and image-to-image with reference images. Triggers on: generate image, create image, make a picture, image gen, hero image, OG image, illustration, edit this image, restyle, image-to-image, put X in a scene.
---

# fal-image — image generation & editing via fal.ai

Generate images from a prompt, or edit/restyle an existing image with a reference. All output is WebP by default. Stdlib-only Python script; no packages to install.

## Usage

Run the bundled script (adjust the path if invoking from elsewhere):

```bash
python ~/.claude/skills/fal-image/scripts/falgen.py --prompt "<description>" --out <path.webp> [options]
```

Then **view the result** (Read the output image) and, if the user is iterating, re-run with a refined prompt. For a batch, loop over prompts in one shell script and run it in the background.

### Text-to-image
```bash
python ~/.claude/skills/fal-image/scripts/falgen.py \
  --prompt "a red fox curled in a snowy pine forest, soft morning light" \
  --size 1216x640 --out fox.webp
```

### Higher quality
```bash
... --model flux-pro          # sharper, slower
... --model recraft           # flat vector / brand illustration
```

### Image edit / reference (image-to-image)
Keep a subject or restyle a source image — pass one or more `--ref` files:
```bash
python ~/.claude/skills/fal-image/scripts/falgen.py \
  --model firered --ref character.png \
  --prompt "place this exact character surfing a big blue wave, keep him on-model" \
  --out hero.webp
```

## Options
| flag | meaning |
|---|---|
| `--prompt` | (required) what to generate/do |
| `--out` | output path (default `fal-image.webp`) |
| `--model` | `flux` (default) · `flux-pro` · `recraft` · `firered` · `nano-banana` · or any `fal-ai/...` id |
| `--size` | `WxH` (e.g. `1216x640`) or a fal named size (`landscape_16_9`, `square_hd`) — ignored by edit models |
| `--ref` | reference image path (repeatable; required for `firered`/`nano-banana`) |
| `--n` | number of images (default 1) |
| `--seed` | fix the seed for reproducibility |

## Model guide
- **flux** (`flux-2/klein/9b`) — fast, good default for concepts/illustration.
- **flux-pro** — higher fidelity when detail matters.
- **recraft** — clean vector/flat brand illustration (can read as "corporate"; prompt for texture if you want a hand-made feel).
- **firered** — image edit: give it a reference and it restyles/re-poses while preserving the subject. Best for character consistency.
- **nano-banana** — Gemini image edit; strong at following a reference and multi-image edits.

## Tips
- Image models **sneak in text/letters** — add "no text, no words, no numbers, no logo" and re-roll any that leak text.
- Avoid trademarked logos/characters and real brand names in prompts.
- Edit models size to the reference's aspect; to hit a specific banner size, generate then crop/compose, or feed a canvas of the target shape.
- Each generation is a few seconds and cheap; **generate, view, re-roll** rather than over-engineering one prompt.

## Auth
Needs a fal.ai key, resolved in this order: `$FAL_KEY` → `~/.config/fal/key` → this skill's `.env`. Get a key at https://fal.ai/dashboard/keys and store it once:
```bash
mkdir -p ~/.config/fal && printf 'YOUR_FAL_KEY' > ~/.config/fal/key && chmod 600 ~/.config/fal/key
```
