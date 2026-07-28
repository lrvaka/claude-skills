# claude-skills

Nine [Claude Code](https://claude.com/claude-code) skills I use daily — media generation,
diagram rendering, prompt engineering for specific image/video models, and a few workflow
tools. Each one is self-contained: copy the directory in and it works.

A skill is a folder with a `SKILL.md` whose frontmatter tells Claude when to load it. Claude
reads the description, decides the skill is relevant, and pulls in the body on demand — so
detailed instructions cost nothing until they're needed.

## Install

Copy the skills you want into your personal skills directory:

```bash
git clone https://github.com/lrvaka/claude-skills
cp -r claude-skills/skills/diagrams ~/.claude/skills/
```

Or all of them:

```bash
cp -r claude-skills/skills/* ~/.claude/skills/
```

Project-scoped instead of global? Use `.claude/skills/` inside the repo. Restart Claude Code
(or start a new session) to pick up new skills.

## The skills

### Media generation

| Skill | What it does | Needs |
|---|---|---|
| **[fal-image](skills/fal-image)** | Text-to-image and reference-based image editing via [fal.ai](https://fal.ai) — FLUX, Recraft, nano-banana. Stdlib-only Python, no SDK. | `FAL_KEY` |
| **[fal-video](skills/fal-video)** | Image-to-video and text-to-video via fal.ai (Kling v3 Pro). Ships verified API schemas in `references/model-specs.md` — the field-name quirks that cause silent 500s. | `FAL_KEY` |
| **[diagrams](skills/diagrams)** | Explanatory diagrams authored as HTML/CSS and rendered to WebP/PNG with a headless browser. The browser owns layout, so alignment never drifts the way hand-placed SVG coordinates do. | Playwright |

The bundled example, rendered by the skill itself with
`render_diagram.py assets/example-flow.html`:

![A three-step explanatory diagram rendered from HTML by the diagrams skill](.github/assets/diagrams-example.webp)

### Prompt engineering

| Skill | What it does |
|---|---|
| **[prompt-gpt-image-2](skills/prompt-gpt-image-2)** | Prompt structure for gpt-image-2: text-rendering rules, edit/preserve patterns, size and quality settings, character consistency across shots. |
| **[prompt-kling-i2v](skills/prompt-kling-i2v)** | Image-to-video prompting for Kling: a prompt formula, camera and motion vocabulary, negative-prompt guardrails, and a QC checklist for keeping a shot list on-model. |

The split is deliberate — the `prompt-*` skills are the **words**, the `fal-*` skills are the
**runners**. You can use either half alone.

### Workflow

| Skill | What it does |
|---|---|
| **[writing-great-skills](skills/writing-great-skills)** | The principles and vocabulary that make a skill predictable rather than a wall of prose. Read this before writing your own. |
| **[grilling](skills/grilling)** | Turns Claude adversarial: it interrogates your plan or design before you build it, instead of agreeing with you. |
| **[research](skills/research)** | Investigates a question against primary sources and writes the findings to a Markdown file in the repo. |
| **[handoff](skills/handoff)** | Compacts the current conversation into a handoff document another agent can pick up cold. |

## Notes on the fal.ai skills

Both resolve the API key in this order, and never store it in the repo:

1. `$FAL_KEY`
2. `~/.config/fal/key`
3. `~/.claude/skills/fal-image/.env`

Both are stdlib-only Python — no `fal` SDK, no `requests`. They submit to the queue endpoint
and poll, which is a couple of dozen lines and removes a dependency that breaks on every
major version.

`references/model-specs.md` in `fal-video` is the part worth reading even if you never use the
script. It records schema details that aren't obvious from the docs — that Kling wants
`start_image_url` and returns HTTP 500 for `image_url`, that `aspect_ratio` is text-to-video
only and also 500s, that `generate_audio` defaults to `true`. Each of those cost a debugging
session to find.

## License

MIT. See [LICENSE](LICENSE).
