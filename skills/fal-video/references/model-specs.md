# Verified fal.ai generation-model specs

Verified API schemas for the gpt-image-2 + Kling stack. **Check this before sending any fal request.**
Source of truth is the fal model `/api` pages (linked). Last verified 2026-07-22.

---

## Images — `gpt-image-2`
- **Text-to-image endpoint id:** `openai/gpt-image-2` (POST `https://queue.fal.run/openai/gpt-image-2`). `fal-ai/gpt-image-2` also resolved in practice, but `openai/...` is the documented id.
- **Edit / image-to-image endpoint id:** `openai/gpt-image-2/edit` ✅ verified 2026-07-22.
  - **REQUIRED:** `image_urls` (list, up to 16 reference images) + `prompt`.
  - **`image_size`** — optional, default `"auto"`. Presets: `square_hd, square, portrait_4_3, portrait_16_9, landscape_4_3, landscape_16_9, auto` OR custom `{"width","height"}`. **`portrait_16_9` = true 9:16** (use this for vertical frames — better than text-to-image's 2:3).
  - `quality` (auto|low|medium|high, default high) · `num_images` (1) · `output_format` (jpeg|png|webp) · `mask_url` (optional inpaint) · `sync_mode`.
  - **Response:** `{ "images": [ { "url", "width", "height", ... } ] }`.
- **Text-to-image sizes:** `1024x1024`, `1024x1536` (portrait 2:3), `1536x1024`. (Text-to-image takes custom WxH; edit takes the named presets incl. `portrait_16_9`.)
- Driven through the `fal-image` skill script (`fal-image/scripts/falgen.py`): `--model openai/gpt-image-2` (t2i) or `--model openai/gpt-image-2/edit --ref key.png --size portrait_16_9` (edit). The script sends `image_size` for gpt-image edits (only firered/nano-banana suppress it). Handles IMAGE models only (reads `res["images"]`).

## Video — `kling 3.0/pro` = fal `fal-ai/kling-video/v3/pro/image-to-video`
- API page: https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video/api
- **REQUIRED:** `start_image_url` (string; **NOT** `image_url` — using `image_url` → HTTP 500). jpg/jpeg/png, max 50MB, min 300px/side, aspect within 1:2.5–2.5:1.
- **`prompt`** (string) — mutually exclusive with `multi_prompt` (send exactly one).
- **`duration`** — string enum, `"3"`–`"15"`, default `"5"`.
- **`generate_audio`** — boolean, default **`true`**. ⚠️ Set **`false`** when you supply your own dialogue/score, unless native audio is wanted.
- **`negative_prompt`** — string, default `"blur, distort, and low quality"`.
- **`cfg_scale`** — float, default `0.5`.
- **`aspect_ratio`** — **NOT accepted** (text-to-video field only; sending it → HTTP 500). Aspect is inherited from the source image.
- Optional: `end_image_url`, `elements` (custom chars, ref as `@Element1`), `shot_type` (`customize`|`intelligent`), `multi_prompt`.
- **Response shape:** `{ "video": { "url": "...mp4", "content_type", "file_name", "file_size" } }` → video at `response.video.url`.
- **Cost reference:** ~$0.35 per 5s (v2.5-turbo pro figure; v3 may differ).
- Fetched via the `fal-video` skill script `falvideo.py` (the fal-image script only reads `res["images"]`, so it can't retrieve video).

### Other Kling endpoints seen on fal (2026-07)
`.../v2.5-turbo/pro/...` (uses `image_url`, `aspect_ratio` allowed), `.../v2.6/pro/...`, `.../v3/turbo/pro/...`, `.../v3/4k/...`, `.../o3/standard|pro/...`. **Field names differ per version** — always re-check the specific version's `/api` page.
