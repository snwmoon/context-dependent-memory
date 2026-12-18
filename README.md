# Context-dependent memory in everyday life

*Flask · SQLAlchemy · Python · R · Hanyang University*

Does returning to a familiar place help people remember a past visit? I independently developed the full Flask backend for the study described in [Choi et al. (2025)](#reference). Over five weeks, the system used smartphone GPS updates to time memory prompts and ask participants where they had been at a particular moment.

## Inside the Flask application

1. [Receive GPS updates](src/app.py#L79). The server checks location stability, the study window, and recent prompts.
2. [Choose a past visit](src/experience_sampling/cue_selection.py). The scheduler balances questions about the current place and other places.
3. [Collect the response](src/app.py#L134). Participants select a location on a map and rate their confidence.
4. [Record the trial](src/models.py). The database tracks place labels, response times, and completion status.

[GPS processing](src/stop_point) groups stays into recurring places. The [aging analysis](https://github.com/snwmoon/memory-retrieval-aging) uses these visit records to study recall.

## Statistical analysis

I reviewed and helped refine selected analyses conducted by the research team.

The [R script](src/analysis/cdm_analysis.R) summarizes recall accuracy, response times, and confidence. Logistic mixed-effects models test whether people recall a visit more accurately [in the same location](src/analysis/cdm_analysis.R#L93) and how this effect varies with [visit frequency](src/analysis/cdm_analysis.R#L154) and [time spent there](src/analysis/cdm_analysis.R#L210).

The script is adapted from the [study’s OSF archive](https://osf.io/wy5hv/files/3szu7) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Participant data are excluded.

## Reference

Choi, Y., Kim, K., **Moon, S.**, Jung, G., Cha, J.-H., & Yim, H. (2025). [Context-dependent memory in the real world: The role of frequency and context dwell time](https://doi.org/10.3389/fpsyg.2024.1489039). *Frontiers in Psychology, 15*, 1489039.
