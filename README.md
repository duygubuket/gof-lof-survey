# Predicting the direction of variant effect: a systematic review of gain- and loss-of-function classifiers

Data and code for the review *Computational Interpretation of Gain- and Loss-of-Function Mutations: A Systematic Survey* (D. B. Bıyık and A. Çakmak, submitted to *Briefings in Bioinformatics*).

The review does not generate new experimental data. This repository holds the values that were extracted from published studies, the study-selection record, and the script that redraws the quantitative figures.

## Contents

```
data/
  frameworks.csv         dataset size, reported performance and feature count for each framework (Figs 8 and 9)
  gof_resources.csv      number of gain-of-function variants per resource (Fig. 5)
  prisma_counts.csv      PRISMA 2020 study-selection counts (Fig. 2)
  included_studies.csv   included studies (27, in 28 reports) and studies excluded at final re-assessment, with DOIs
scripts/
  make_figures.py        redraws Figs 5, 8, 9 and 11
figures/                 output folder
```

## Usage

```bash
pip install -r requirements.txt
python scripts/make_figures.py
```

To print the manuscript's reference numbers in the figure labels, pass the LaTeX auxiliary file:

```bash
python scripts/make_figures.py --aux path/to/main.aux
```

Fig. 11 is a toy example, not real data: 95 LoF and 5 GoF variants, where three GoF variants are ranked first and the other two have 48 and 63 LoF variants ranked above them. The script prints AU-ROC = 0.766 and AP = 0.630.

## Data notes

- Values in `frameworks.csv` were compiled from the original publications for the manuscript figures; the `value_source` column records their origin.
- For GENTLY the midpoint of the reported AU-ROC range (0.862–0.946) is plotted.
- MissION and GENTLY use their published 2026 versions, not the preprints.
- The search strategy, eligibility criteria and selection process are described in Section 2 of the manuscript.

## Search

Databases: PubMed, Web of Science and Google Scholar (initial search autumn 2025), updated by citation searching and targeted searches through 2026.

## License

Code: MIT (see `LICENSE`). Data tables: CC BY 4.0. Values extracted from published studies remain the work of their original authors; please cite them.

## Citation

If you use this repository, please cite the review (see `CITATION.cff`).
