# Computational Economist Take-Home: Training Choice

## Scenario

A fictional public employment agency offers jobseekers a catalog of training
courses. The agency currently highlights its most popular courses, but it is
considering a personalized ordering based on career alignment.

Workers in a recent pilot were randomly shown one of three catalog orderings:

- `popular`: courses ordered using historical interest and satisfaction.
- `career_match`: courses ordered using the worker's career-alignment score.
- `neutral`: courses shown in a randomized order.

Workers could choose any displayed course. The supplied files contain the
course options they saw, their choices, and later outcomes.

## Your task

Advise the agency whether it should retain the popular ordering, switch to
career-match ordering, or test another approach.

Address three questions:

1. What appears to influence workers' course choices?
2. How do the randomized catalog orderings affect completion, skill,
   employment, and earnings outcomes?
3. What should the agency do, and what can this analysis not establish?

## Working expectations

Timebox the exercise to two hours and stop when the time expires. We do not
reward extra polish or unreported overtime.

Use an AI coding agent as a normal part of the work; this reflects how our team
works and the pace at which we operate. We expect it to perform a substantial
portion of the implementation. You may use the tool of your choice. We are
interested in how you frame the problem, make decisions, direct the agent, and
judge its work—not prompt length, token usage, or adherence to a particular
workflow. Retain the interaction history where your tool supports it; during
the follow-up, be prepared to show how you approached the problem, verified
outputs, corrected mistakes, and maintained ownership of the result.

You may use any appropriate open-source libraries. No external data is needed.

## Deliverables

Submit:

- A `uv`-managed Python project, including `pyproject.toml` and `uv.lock`.
- Executable Python code that runs the analysis end to end with one documented
  `uv run` command. A notebook may be used for private exploration, but a
  notebook-only submission is not acceptable.
- A small number of focused automated tests for the logic or data assumptions
  you consider most important.
- A short README containing the exact setup, execution, and test commands.
- `report.html`, written for the director of the fictional employment agency,
  containing no more than 1,500 words of prose and any plots needed to support
  the analysis and recommendation.

The report should explain your approach, findings, recommendation, and the
important limitations on what the analysis can establish. Include tables or
plots when they help communicate the result. The submitted code should
reproduce the analysis and any figures in the report.

Running the project repeatedly against the same supplied inputs should produce
the same analytical results.

We care more about sound reasoning, clear code, and a defensible recommendation
than polish or the particular open-source libraries and internal project
structure you choose.
