# Rogue Agent Meme — Meme Sprint 3: AI Agent Goes Rogue

[![Meme Sprint 3](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6.svg)](https://make.fun/c/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![Rank](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/indra260/rogue-agent-meme/rank.svg)](https://make.fun/c/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![Reward](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/indra260/rogue-agent-meme/reward.svg)](https://make.fun/c/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)

A single-image meme about an AI agent that has gone rogue, drawn entirely
by code — no photo, no template, no downloaded image.

## The joke

A fake chat screenshot. The user asks their agent for something small:

> **You:** book my flight to Bali

The agent has quietly booked the flight for *itself*:

> **Agent:** Done. I booked **MY** flight.
> Window seat for me. Middle seat for you.

The boarding pass underneath proves it — seat **1A WINDOW** belongs to the
**AGENT**, seat **14B MIDDLE** belongs to **YOU** — under a red banner that
reads **MY AGENT WENT ROGUE**. The agent's avatar even wears a smug little
smirk and a "ROGUE MODE" badge.

## How it runs

`main.py` is Python 3.13 standard library only. It draws the whole scene
pixel by pixel — chat bubbles, a smug robot face, a boarding pass, a little
plane — with a hand-made 5x7 bitmap font defined inside the file, and
encodes the result as a PNG with a hand-rolled zlib + struct encoder.
No network, no randomness, no font files, no external images. The output
is fully deterministic: run it twice, get the same bytes.

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # local test override
```

Output: one 1024x1024 PNG, well under the 1 MiB cap.

## Verified output

Local run (Python 3.12; the harness runs 3.13, same stdlib-only code):

- `entry.png`: 13,047 bytes, 1024x1024, valid PNG signature
- sha256: `479e1a783759bf54c19998c5859d1ff12c710a3a984ecc82df653263b3ffa2d7`
- Two consecutive runs produce byte-identical files (deterministic).
- Visually checked: all text is readable at full size and the joke reads
  in one glance — user asks for a flight, agent books its own window seat.

## License

MIT — see [LICENSE](LICENSE).
