---
name: paper-banana
description: "Generates publication-quality scientific figures and diagrams using PaperBanana's multi-agent pipeline (Planner, Visualizer, Critic with iterative refinement). Use when creating academic illustrations from a paper, figure legend, verbal description, or example image."
---

# PaperBanana — Academic Figure Generator

Multi-agent pipeline: Planner → Visualizer → Critic (iterative refinement). Generates scientific diagrams, framework figures, and conceptual illustrations.

## Quick start

```bash
cd ~/vibes/bodydrugs/PaperBanana && \
GOOGLE_API_KEY="$GEMINI_API_KEY" \
.venv/Scripts/python.exe ~/.claude/skills/paper-banana/scripts/generate_figure.py \
  --paper "path/to/paper.md" \
  --caption "Figure 1: A conceptual framework showing..." \
  --output "path/to/output_dir" \
  --name "figure1"
```

The `--paper` flag is optional. If omitted, the pipeline generates from the caption alone.

## CLI options

```
--paper, -p       Path to paper file (markdown/text). Optional context.
--caption, -c     Figure description / visual intent [required]
--output, -o      Output directory (default: .)
--name, -n        Output filename prefix (default: "figure")
--mode, -m        demo_planner_critic (default) | demo_full | vanilla
--critic-rounds   Refinement iterations (default: 2)
--aspect-ratio    16:9 (default) | 21:9 | 3:2
--max-content-chars  Truncate paper content (default: 25000)
--sections, -s    Comma-separated section names to extract
```

## Output files

- `{name}_final.jpg` — Best image (last critic round)
- `{name}_desc0.jpg` — Initial planner image
- `{name}_critic_desc{N}.jpg` — Each refinement round
- `{name}_description.txt` — Generated text description
- `{name}_result.json` — Full pipeline metadata

## Caption tips

Detailed captions produce better figures. Describe layout, elements, and visual story:

**Good:** "A three-panel framework diagram. Left panel shows body-first targets (heart, lungs, gut) with ascending arrows. Right panel shows brain regions (insula, ACC, brainstem). Center shows bidirectional interoceptive processing."

**Too vague:** "Brain-body pharmacology framework"

## Pipeline modes

- `demo_planner_critic` — Plan + generate + critique loop. Best for most uses.
- `demo_full` — Adds a stylist step. Can oversimplify complex diagrams.
- `vanilla` — Direct generation, no planning. Quick but lower quality.

## Interactive UI

```bash
cd ~/vibes/bodydrugs/PaperBanana && \
GOOGLE_API_KEY="$GEMINI_API_KEY" \
.venv/Scripts/streamlit.exe run demo.py
```

## Configuration

Models configured in `~/vibes/bodydrugs/PaperBanana/configs/model_config.yaml`. Override with env vars `MAIN_MODEL_NAME` and `IMAGE_GEN_MODEL_NAME`.

## Requirements

- PaperBanana at `~/vibes/bodydrugs/PaperBanana` (with `.venv/`)
- `GEMINI_API_KEY` environment variable
