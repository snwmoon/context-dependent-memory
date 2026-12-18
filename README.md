# Context-dependent memory in everyday life

*Research · Hanyang University · Python and scikit-mobility*

Does returning to a place help you remember a previous visit? [Choi et al. (2025)](#reference) examined how often people visited a location and how long they spent there before a memory test.

## From GPS traces to visits

- [Detect stays](visits.py) filters imprecise GPS readings and identifies intervals spent within a small area.
- [Group repeated visits](places.py) clusters nearby stays, then summarizes each place by its median coordinates and visit count.

**Data** · Five weeks of smartphone location tracking and in-the-moment memory prompts. This selection covers spatial processing and excludes location records, maps, and participant messaging.

## Reference

Choi, Y., Kim, K., **Moon, S.**, Jung, G., Cha, J.-H., & Yim, H. (2025). [Context-dependent memory in the real world: The role of frequency and context dwell time](https://doi.org/10.3389/fpsyg.2024.1489039). *Frontiers in Psychology, 15*, 1489039.
