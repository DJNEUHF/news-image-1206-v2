[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/DJNEUHF/news-image-1206-v2/rank.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/DJNEUHF/news-image-1206-v2/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# news-image-1206-v2

A 1024×1024 newspaper front page summarising Sunday 6 December 2026 across 36 stories and 13 hand-drawn scenes, with a Node orchestrator and Python PIL drawing script. The page covers the day's biggest stories — the Reko Diq hostage killings, the first US military firing-squad execution since 1961, five tankers on fire in the Strait of Hormuz — plus a 12-item ALSO strip, a 14-point world map strip and a sourced footer. All art is hand-drawn programmatically with PIL primitives; no photographs and no external images.

## How to Run

Requires Node and Python 3 with Pillow installed.

```sh
node main.ts
```

This runs `draw.py` (ten-second timeout, falling back to the shipped `entry.png` if drawing fails) and copies the finished `entry.png` into the output directory (`$MAKEFUN_OUTPUT_DIR` when set, otherwise a local `out` folder). To draw the image directly:

```sh
python3 draw.py
```
