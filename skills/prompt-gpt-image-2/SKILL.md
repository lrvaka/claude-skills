---
name: prompt-gpt-image-2
description: Write high-quality prompts for gpt-image-2 (text-to-image and image-edit, run via fal-ai/gpt-image-2). Use whenever composing or refining a gpt-image-2 prompt — hero frames, storyboards, character sheets, UI mockups, ads, infographics, or reference-based edits/compositing. Distills OpenAI's official gpt-image prompting guide into a repeatable structure, text-rendering rules, edit/preserve patterns, and size/quality settings. Triggers on: gpt-image, gpt-image-2, image prompt, storyboard prompt, character sheet, image edit, inpaint, compositing, text in image, prompt this image.
---

# prompt-gpt-image-2 — the gpt-image-2 prompting playbook

Source of truth: OpenAI's *GPT Image Models — Comprehensive Prompting Guidance* (developers.openai.com cookbook), condensed into an operational checklist. Use this to author the `--prompt` string you pass to `fal-image` with `--model fal-ai/gpt-image-2`. This skill is the WORDS; `fal-image` is the RUNNER.

These notes target gpt-image-2 specifically. Other image models (flux, Recraft) have different prompt sensitivities — don't assume this transfers.

## The prompt order (use this every time)

Organize top-down, one logical section per line break:

**BACKGROUND / SCENE → SUBJECT → KEY DETAILS → CONSTRAINTS**

Also state the **use case up front** ("a cinematic storyboard sheet", "a UI mockup", "a product ad") — it sets the model's mode and polish level. Format (paragraph, tags, JSON) matters less than clarity; prefer readable prose you can maintain.

## Specificity + quality cues

- Name the **medium explicitly**: photograph / watercolor / 3D render / oil painting / claymation.
- For realism, put **"photorealistic"** in the prompt, plus "professional photography" / "real photograph".
- Use concrete **materials, shapes, textures** — "brushed steel", "cracked leather", "matte fibrous paper" — not "nice" or "high-quality".
- **Avoid decorative filler** ("cinematic", "award-winning", "8k masterpiece") unless it's doing real stylistic work — clean professional description usually beats adjective soup.

## Composition control

- **Viewpoint:** close-up / wide / top-down / over-the-shoulder.
- **Perspective:** eye-level / low-angle / high-angle / dutch.
- **Lighting & mood:** soft diffuse / golden hour / high-contrast / practical sources only.
- **Placement, when layout matters:** "logo top-right", "subject centered, negative space left".
- **People & pose:** state scale + body framing + gaze + object interaction — "full body, feet included", "hands gripping the handlebars", "looking off-frame left". This fixes proportion and gaze errors.

## Text rendering (gpt-image-2 is strong at this — exploit it)

- Put the literal string in **quotes** or **ALL CAPS**: the screen reads `"UNDER REVIEW"`.
- Specify **typography as a constraint**: font style, size, color, placement.
- **Spell tricky/brand words letter-by-letter** for accuracy.
- Use **quality `high`** (or `medium`) for small text, dense panels, multi-font layouts.
- For exact copy: demand **"verbatim rendering, no extra characters"**.
- When you want NO text, say so plainly: **"no text, no words, no letters, no numbers, no logos"** — and re-roll leaks. (In a storyboard sheet, allow text only in the one panel that needs an on-screen message.)

## Multi-image references & compositing (edit mode)

- Reference each input **by index + description**: "Image 1: the character… Image 2: style reference…".
- State the interaction: "apply Image 2's style to Image 1", "put the subject from Image 1 into the scene in Image 2".
- **Lock preservation explicitly:** "do not change anything else."

## Editing / inpainting — separate CHANGE from KEEP

- Say **"change only X"** + **"keep everything else the same"**, and **repeat the preservation list every iteration** to stop drift.
- Name invariants literally: saturation, contrast, layout, camera angle, surrounding objects, face, pose, hair.
- Common workflows:
  - **Style transfer** — describe palette/texture/brushwork to preserve; specify new content.
  - **Virtual try-on** — lock face/body/pose/hair/expression; change only the garment (realistic fabric).
  - **Object removal / large edit** — use high input fidelity when likeness must survive.
  - **Lighting/time-of-day** — change weather/shadows; preserve camera angle + object placement.
  - **Character consistency** — feed the locked hero frame as `--ref` and re-state the forensic description each time.

## Parameters (via fal-image flags / fal-ai/gpt-image-2)

- **Quality:** low = fast/high-volume · medium = balanced · **high = small text, infographics, close-up portraits, identity edits**.
- **Sizes (both edges multiples of 16, ratio ≤ 3:1):**
  - `1024x1024` square · `1024x1536` portrait (9:16-ish, vertical) · `1536x1024` landscape · `2560x1440` 2K.
- Fix a **`--seed`** once a look works so you can reproduce and make single-variable edits.

## Iteration discipline

Start from a clean base prompt; refine with **small single-change follow-ups** ("warmer light", "remove the extra tree"). Reuse context ("same style as before") but re-specify critical details if drift appears. Change **one variable at a time** and log the seed.

## Common mistakes

- Overloading one prompt instead of iterating.
- Generic stock-photo language instead of an authentic, specific scene.
- Forgetting to lock invariants on multi-step edits → cumulative drift.
- Omitting typography constraints when text accuracy matters.
- Treating camera specs as physics rather than compositional intent.

## Quick template

```
A [use case] in [medium/style].
[Scene/background — textures, palette, lighting, mood.]
[Subject — who/what, forensic detail, wardrobe, pose, gaze.]
[Key details — props, secondary elements, placement.]
[Text: "EXACT STRING" in [placement], or: no text anywhere.]
[Constraints — keep/avoid; camera; composition.]
```

## Pipeline note

For a 12-panel storyboard sheet: one use-case line ("a cinematic storyboard sheet: grid of exactly 12 panels, 3 columns by 4 rows, thin gutters, each panel vertical 9:16"), then a **RECURRING CHARACTERS** block with forensic, identical descriptions, then **PANEL 1…12** each as one specific beat. Restate the character block verbatim on every re-roll to hold identity. See the combined mind map: `prompt-mindmap-gpt-kling.md`.
