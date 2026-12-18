# Context-dependent memory in everyday life

*Research · Hanyang University · Python and scikit-mobility*

Does returning to a place help you remember a previous visit? [Choi et al. (2025)](#reference) studied this question using five weeks of smartphone location tracking and memory prompts delivered during daily life.

## Code guide

- [Stay detection and clustering](src/stop_point) filters GPS fixes, groups visits into places, and assigns later visits to existing or new clusters.
- [Prompt timing](src/experience_sampling/prompt_timing.py) checks location stability, time of day, and prior prompts before drawing a sampling time.
- [Cue selection](src/experience_sampling/cue_selection.py) balances same-place and different-place questions and skips answered visits.
- [Time utilities](src/trac_lib.py) calculate visit midpoints and convert timestamps.

The sampling functions are extracted from the study application. Participant data, deployment code, and messaging integrations are excluded.

## Reference

Choi, Y., Kim, K., **Moon, S.**, Jung, G., Cha, J.-H., & Yim, H. (2025). [Context-dependent memory in the real world: The role of frequency and context dwell time](https://doi.org/10.3389/fpsyg.2024.1489039). *Frontiers in Psychology, 15*, 1489039.
