# Computational Economist Take-Home: Training Choice

Started: 7:32 PM
Stopped: 9:38 PM
Length: 2 hours, 6 minutes

## Setup

Prior to the first push to GitHub and starting the timer, I ran the following to prepare the project folder:

```bash
# Not shown: I create a new GitHub repo with an auto-generated `.gitignore`.
git clone git@github.com:RileyTheEcon/r-takehome-assessment.git .
git status # check ready

setx UV_CACHE_DIR D:\Users\RC\.uv-cache # set cache to local drive
uv init --package
uv add pandas numpy statsmodels matplotlib pathlib logging nbformat nbclient nbconvert ipykernel patsy
uv add --dev pytest jupyter
```

## Execution

To run the project, it may be necessary to run `uv sync`, but otherwise the following will suffice.

```bash
uv run conlon-assessment
```

A new `report.html` should appear in the top-level directory.

