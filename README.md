# AFTER YOU

[![Watch AFTER YOU](poster.png)](https://dieg0raf.github.io/after-you/)

**[Watch it](https://dieg0raf.github.io/after-you/)** (2:01, with sound) · [Full quality](https://github.com/Dieg0raf/after-you/releases/latest)

A trailer about where AI might take us. An AI was asked what it thinks happens next, and it gives three endings. It is a guess, not a prediction.

Written, rendered and scored in code by Claude, from my prompts. No filmed footage, and the voices are computer-made.

## Made with

| | |
| --- | --- |
| Anthropic model | Claude Opus 5.6 (`claude-opus-5-6`), the only one used |
| Reasoning level | High |
| Tool | Claude Code, in T3 Code |
| Date | 24 December 2026 |

## Code

Python, [Blender](https://www.blender.org) and FFmpeg. Everything is in [`source/`](source).

| File | What it does |
| --- | --- |
| `f2_a.py`, `f2_b.py`, `f2_c.py` | the shots: scene, lights, camera |
| `f2_cosmos.py` | the black hole and the galaxy, worked out in numpy |
| `f2_kit.py`, `common.py` | shared Blender helpers |
| `f2_screen.py` | the text typed on the laptop |
| `f2_tts.py`, `f2_synth.py`, `f2_audio.py` | voices, instruments, score and mix |
| `f2_edl.py`, `f2_edit.py` | timeline, colour, titles, final cut |
| `flick.py`, `f2_fcheck.py`, `f2_asr.py` | checks: bad frames, sync, flashing, speech |

The models, textures and rendered frames are too big to keep here, so the code is for reading and won't run as is.

## Credits

City lights, star map, rover and spacesuit: NASA (no endorsement implied). Planet maps: [Solar System Scope](https://www.solarsystemscope.com/textures/) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), changed for the film. Props, skies and surfaces: [Poly Haven](https://polyhaven.com) (CC0). Voices: [Kokoro](https://github.com/hexgrad/kokoro).
