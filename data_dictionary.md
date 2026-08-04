# Training Choice Data Dictionary

All people, courses, and outcomes are synthetic.

## `course_options.csv`

One row per worker-course option shown in the pilot.

| Field | Meaning |
|---|---|
| `worker_id` | Stable worker identifier |
| `catalog_arm` | Randomized catalog ordering |
| `course_id` | Stable course identifier |
| `course_name` | Operational course label |
| `course_skill_family` | Primary skill family taught |
| `display_rank` | Position shown to the worker, where 1 is first |
| `interest_score` | Worker's pre-choice interest rating, from 1 to 5 |
| `career_alignment_score` | Agency estimate of career alignment, from 1 to 5 |
| `schedule_compatible` | Whether the listed schedule matched stated availability |
| `effort_hours_week` | Expected weekly effort |
| `historical_satisfaction_score` | Prior participant satisfaction, from 1 to 5 |
| `chosen` | Whether the worker selected the course |

## `worker_outcomes.csv`

One row per worker before data-quality issues.

| Field | Meaning |
|---|---|
| `worker_id` | Stable worker identifier |
| `target_skill_family` | Skill family associated with the worker's stated target |
| `unemployment_duration_months` | Months unemployed at application |
| `prior_monthly_wage` | Monthly wage before unemployment |
| `baseline_assessment` | Pre-course skill assessment, from 0 to 100 |
| `chosen_course_id` | Selected course |
| `completed` | Whether the selected course was completed |
| `course_satisfaction` | Follow-up course rating, from 1 to 5 |
| `post_assessment` | Follow-up skill assessment, from 0 to 100 |
| `employed_6m` | Whether employed at six months |
| `monthly_wage_6m` | Monthly wage at six months; unavailable when not employed |
| `total_earnings_6m` | Total employment earnings during the six-month period |

The files are operational extracts and may contain data-quality issues. Make
proportionate decisions and document assumptions.

