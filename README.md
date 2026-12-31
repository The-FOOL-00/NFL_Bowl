# NFL Big Data Bowl 2027 — Analysis Repository

Code, writeup, and figures for a submission to the [NFL Big Data Bowl 2027](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027) (Kaggle, National Football League / AWS). Theme: uncovering non-obvious linkages between 10 Hz Scouting Combine sensor tracking and regular-season NFL performance.

## Data is NOT included in this repository

The competition data is licensed **CC BY-NC 4.0** and the competition rules prohibit redistributing it. Per the rules, this repo contains **no competition data files** — only code, derived aggregate statistics, writeup, and figures.

To reproduce the analysis:
1. Download the dataset from the [competition data page](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data) (requires accepting the competition rules on Kaggle).
2. Place the CSVs in a local `data/` directory (gitignored).
3. Run the pipeline scripts (see `src/`) or the public Kaggle notebook linked below.

## Repository layout

- `writeup/` — competition writeup (markdown, ≤2,000 words)
- `notebooks/` — submission notebook source
- `kaggle_notebook/` — notebook version pushed to Kaggle
- `src/` — analysis pipeline code
- `validation/` — robustness checks and aggregate result tables
- `figures/` — writeup figures and Kaggle card image
- `scratch/`, `backup/` — working notes and earlier drafts

## Public Kaggle notebook

The executed, public notebook attached to the submission: https://www.kaggle.com/code/thefool00/quantifying-the-arc

## License

Code in this repository is provided for review and reproducibility of the competition submission. Competition data remains under its original CC BY-NC 4.0 license and is not included here.
