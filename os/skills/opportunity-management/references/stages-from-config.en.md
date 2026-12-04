# Stages, probabilities and thresholds from the instance config

The stages, probabilities and aging thresholds written in `SKILL.md` are the **defaults** of a B2B
funnel with six stages plus `lost`. The instance can declare its own in a pipeline configuration
file (for example `company/commerciale/pipeline-config.yaml`): if the file exists, it wins, and
`SKILL.md` is only the fallback.

## What the config can hold

| Key | Content | Default (from `SKILL.md`) |
|-----|---------|----------------------------|
| `stages` | Map of stage to probability (0–100) | discovery 20, technical-alignment 30, proposal-sent 40, negotiation 60, contract-sent 80, won 100, lost 0 |
| `aging` | Thresholds in days: `attention`, `warning`, `critical` | 7, 14, 21 |
| `segments` | List of segments allowed in the `segment:` field | those in `config/company.yaml` |
| `target_weighted` | Weighted-value goal used to compute coverage | none |

## Rules

1. **Read the config first.** Before computing probability or aging, look for the instance's
   pipeline configuration file. If it is missing, use the defaults and say so in one line.
2. **Probability is never written by hand.** It comes from `stages[stage]` in the config, and
   `value-weighted = round(value-gross * probability / 100)` is recomputed on every stage change.
3. **Aging thresholds follow the config.** Read the bands of section 3 of `SKILL.md` like this:
   - Attention: `days_idle` ≥ `attention`, or next step overdue by no more than `attention` days;
   - Warning: `days_idle` ≥ `warning`, or next step overdue between `attention` and `warning`, or `status-flag: blocked` for more than `attention`;
   - Critical: `days_idle` ≥ `critical`, or an open `severity: high` blocker, or next step overdue by more than `warning`.
4. **An unknown stage is an error.** If an opportunity has a stage that is not in the map, flag it
   to the owner instead of guessing the probability.
5. **The board stays a view.** Changing the config does not rewrite opportunities: regenerate the
   board and recompute weighted values at the next edit.
