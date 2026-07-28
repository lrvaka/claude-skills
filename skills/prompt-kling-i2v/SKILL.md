---
name: prompt-kling-i2v
description: Write high-quality image-to-video prompts and run a consistent still→motion workflow for Kling (run via fal-ai/kling-video/v3/pro/image-to-video). Use whenever animating a still into a clip, describing camera moves/subject motion, or planning a shot list that stays on-model across shots. Distills Kling AI's official image-to-video workflow guide into a prompt formula, motion/camera vocabulary, negative-prompt guardrails, and QC checklist. Triggers on: kling, image-to-video, i2v, animate this frame, motion prompt, camera move, shot list, make a video from an image, video prompt.
---

# prompt-kling-i2v — the Kling image-to-video prompting playbook

Source of truth: Kling AI's *How To Combine Text-To-Image And Image-To-Video* workflow guide, condensed into an operational checklist. Use this to author the motion `--prompt` you pass to `fal-video` with `--model fal-ai/kling-video/v3/pro/image-to-video`. This skill is the WORDS + WORKFLOW; `fal-video` is the RUNNER.

Kling v3 Pro is the target video model here. The input still is expected to come from a text-to-image model such as gpt-image-2.

## The core idea

**Text-to-image designs the keyframe → image-to-video animates it.** Lock the look once (character sheet + reference kit), then reuse it across shots so identity, palette, and lens feel don't drift. Motion sells the shot; consistency keeps viewers watching.

## The base prompt order (fixed, so the model parses the same way every time)

**[Subject] + [Pose/Action] + [Environment] + [Camera/Lens] + [Lighting/Color] + [Style/Quality] + [Timing/Motion]**

Reserve an explicit **motion slot** that carries the still into video, e.g.:
`"35mm lens, shallow depth of field, slow dolly in, 6-second move."`
Keep wording stable across shots (pick "brown" OR "brunette", never both).

## Motion & camera vocabulary

- **Camera moves:** slow dolly in / push-in, dolly out, pan left–right, tilt up–down, crane/boom, orbit/arc, tracking follow, handheld sway, static locked-off, whip pan, rack focus.
- **Subject motion:** describe ONE clear primary action + intensity ("she slowly turns her head and smiles", "hair drifts in a light breeze", "steam rises and curls"). Over-stuffing motion = warping.
- **Speed/feel words:** slow, gradual, gentle, subtle, drifting vs. sharp, sudden, snap. For ads, keep hero moves smooth and readable.
- **Duration:** design for **4–6 seconds** per shot with a clear start and end state.

## Keyframe design (what makes I2V succeed)

- Give each shot a **clean start frame and intended end state**; match light, palette, and lens so style stays fixed.
- **Stabilize identity with references:** front / three-quarter / side angles under similar lighting. Multi-angle refs let Kling "remember" the character/prop across moves (Element Library / reference kit).
- **Motion Control (when consistency is non-negotiable):** upload a 3–30s reference video to force a specific action/expression instead of gacha-rolling random motion.

## Negative prompt & quality guardrails (keep a living "never list")

Block common failures: `no extra fingers, no warped hands, no asymmetry, no face morphing, no color shift, no flicker, no watermark, no over-sharpening, no motion blur (for product macro), no background warping`. Add scene-specific guards and version the list (v1.2, v1.3).

## Consistency system (one-person-studio → studio look)

1. **Character sheet & reference kit** — core traits (hair, eyes, skin, age, body, signature wardrobe) + HEX colors + 3 face angles + one hero frame per location + a Do/Don't row. Keep in `/refs`.
2. **Base prompt & camera template** — the fixed-order prompt, duplicated per shot.
3. **Negative prompt list** — the versioned never-list, referenced by every render.
4. **Seed / variations / A/B log** — fix a baseline seed; change ONE variable at a time; log `shot, seed, lens, lighting`; save winners to a "golden samples" folder with WHY notes.
5. **Reusable style package** — bundle look-bible + templates + negatives + refs + golden samples + LUT + export presets under `/brief /prompts /refs /samples /exports`.

## Motion + QC pipeline

- **Specs first, locked early:** 1080×1920 / 30fps vertical social · 3840×2160 / 24fps cinematic · 60fps high-motion. Keep the SAME aspect ratio across all shots.
- **Draft-then-judge:** render a low-quality draft to judge cadence first. If it looks "soapy", shorten step length / reduce smoothing / add micro-jitter only where needed.
- **Shot-to-shot locks:** reuse smoothing values, lens, camera height, move speed, and one master LUT within a scene so it feels like one place and time.
- **Artifact scan every shot:** ghosting, shimmer, edge tears, banding, warped hands/props. Fix with de-flicker / denoise / deband / micro re-render — avoid aggressive sharpening (halos). If an issue repeats, fix the **negative prompt or reference kit** before regenerating.
- **Delivery:** review on phone AND desktop at native res; export platform-native aspect/fps/bitrate; design for compression (slightly higher master bitrate, avoid tiny shimmering patterns).

## Quick template

```
[Subject, on-model per reference] [primary action, one clear motion].
[Environment, matching the source still.]
[Camera: move + lens], [lighting/color continuous with the still],
[style/quality], [duration] second move.
Negative: [versioned never-list].
```

## Pipeline note

A repeatable episode flow: lock script → lock style → gpt-image-2 storyboard sheet → extract each 9:16 frame (gpt-image-2) → animate each frame here with Kling v3 Pro. One clean camera move + one subject action per 5–6s beat; keep the negative list and seed stable across the episode. 
