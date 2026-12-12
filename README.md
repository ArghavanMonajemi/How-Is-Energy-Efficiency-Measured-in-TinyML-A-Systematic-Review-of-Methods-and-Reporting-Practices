[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25133822.svg)](https://doi.org/10.5281/zenodo.25133822)
# How Is Energy Efficiency Measured in TinyML? A Systematic Review of Methods and Reporting Practices

Data, code and protocol documents for the systematic review *"How Is Energy Efficiency
Measured in TinyML? A Systematic Review of Methods and Reporting Practices"*
(reported following PRISMA 2020).
 
The review examines how energy efficiency is measured and reported in TinyML optimization
research published between 2018 and 2025. This repository holds what is needed to inspect
and reproduce it: search strings and raw database exports, screening records, eligibility
criteria, the extraction dataset, analysis scripts and figures.
 
- **Searches:** IEEE Xplore, ACM Digital Library, Scopus, Web of Science (26-28 May 2026);
  forward snowballing with ResearchRabbit (14 June 2026)
- **Corpus:** 46 included studies (2018-2025): 41 from the database search (435 papers
  assessed at full text) and 5 from snowballing (56 assessed)

## Review flow
 
| Stage | Records |
|---|---:|
| Retrieved from four databases | 9,669 |
| After deduplication | 6,546 |
| Sent to full-text assessment after title and abstract screening (ASReview) | 442 |
| Included from the database search | 41 |
| Added by forward snowballing | 5 |
| **Final corpus** | **46** |
 
Exclusion reasons at the full-text stage and the complete screening procedure are in
[`protocol/eligibility_criteria.md`](protocol/eligibility_criteria.md).

## Contents
 
| Path | What it holds |
|---|---|
| `protocol/` | `eligibility_criteria.md` (criteria IC1-IC7, screening procedure, extraction rules); `search_strings.md` (exact queries, run dates and record counts per database) |
| `search/` | Raw exports from each database (RIS, BibTeX), one folder per database |
| `screening/` | `after_deduplication.csv` (6,546 unique records); `asreview_relevant_Exported_Items.csv` (records marked relevant in ASReview) |
| `data/` | `extracted_data.xlsx`: one row per included study (46 rows) |
| `analysis/` | `01_make_statistics.py`, `02_trend_tests.py`, and their outputs in `results/` |
| `figures/` | Figures used in the paper (`fig<NN>_<slug>.pdf`) |
| `bibliography/` | `references.bib` |

## Methods in brief
 
- **Search.** One database-neutral query combining three concept groups (hardware, machine
  learning, energy) with `AND`, adapted to each database's syntax. Technique-specific terms
  such as quantization or pruning were left out on purpose, so that retrieval is not biased
  toward particular optimization methods. See `protocol/search_strings.md`.
- **Screening.** Deduplication in Zotero; title and abstract screening with ASReview (active
  learning, support vector machine with TF-IDF features, one reviewer), stopped after 100
  consecutive irrelevant records; full-text assessment against seven inclusion criteria.
  Screening was deliberately strict: doubtful cases were excluded.
- **Citation expansion.** Forward snowballing from the 41 studies retained from the database
  search, assessed with the same criteria.
- **Extraction.** When a paper reported several configurations, one result per metric was
  selected by fixed rules (explicit accuracy threshold first, then the authors' highlighted
  configuration, then physical measurement over simulation). Because tasks, baselines and
  metrics differ across studies, extracted values are used descriptively and are not ranked
  or aggregated.

## Dataset

[`data/extracted_data.xlsx`](data/extracted_data.xlsx) (sheet `Sheet1`) has one row per included study (46 rows). Columns:

| Group | Columns |
|---|---|
| Bibliographic | `id`, `DOI`, `title`, `year`, `venue`, `publication type` |
| Context | `Application Domain`, `Task`, `Dataset` |
| Hardware | `Target Hardware`, `Hardware Class` |
| Model | `ML architecture`, `precision` |
| Optimization | `primary optimization category`, `Secondry optimization category`, `specific optimization method`, `optimization target`, `baseline comparator` |
| Evaluation | `energy power metric`, `energy power values`, `accuracy metric`, `accuracy requirement`, `latency inference time`, `measurement type`, `measurement setup` |
| Notes | `main findings`, `limitations`, `notes on comparability` |
| Assigned categories | `ML architecture category`, `precision category`, `hardware families` |


## Reproducing the results

Requires Python 3.9 or newer. The scripts were last run with Python 3.12 and pandas 3.0.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python analysis/01_make_statistics.py
python analysis/02_trend_tests.py
```

Run the scripts from any directory; they find the data through their own location.

| Script | Reads | Writes |
|---|---|---|
| `01_make_statistics.py` | `data/extracted_data.xlsx` | `analysis/results/generated_results_statistics.xlsx` (16 worksheets of summary tables: publications per year, optimization categories and their combinations by phase, hardware platforms and families, ML architectures, precision, measurement types and others) |
| `02_trend_tests.py` | `data/extracted_data.xlsx` | `analysis/results/trend_tests.txt` |

`01_make_statistics.py` exits with an error if a category cell in the dataset is empty or
is not one of the allowed labels. In the summary tables, publication years are grouped into
three phases: 2018-2020, 2021-2023 and 2024-2025.
 
`02_trend_tests.py` tests whether yearly publication counts are uniform (chi-square) and
whether they increase over time (Kendall tau-b, Poisson regression). It exits with an error
if the results no longer match the numbers in the paper. Expected output:
 
```
yearly counts 2018-2025: [1, 1, 4, 6, 6, 5, 12, 11]
chi2(7) = 20.09, p = 0.0054
Kendall tau-b = 0.74, p = 0.0120
Poisson IRR/year = 1.33 (95% CI 1.16-1.54), p = 0.0001
dispersion = 0.66
```

## Data notes
 
- Records are identified by DOI, title and year. The files in `search/` and `screening/` are
  exports from the databases and Zotero and include the abstracts supplied by the
  databases; full texts are not redistributed.
- The dataset reflects database contents on the search dates above. Re-running the queries
  later will return different numbers.

## Licences
 
- Code (`analysis/`): MIT, see `LICENSE`.
- Data and documents authored for this review (`data/`, `protocol/`, `figures/`):
  CC BY 4.0, see `LICENSE-DATA`.
- `search/` and `screening/` contain bibliographic records exported from third-party
  databases. They are provided for transparency, and the original terms of those databases
  apply to that metadata.

## Citation
 
See `CITATION.cff` (GitHub: "Cite this repository").
 
> Monajemi, A., & Pir mohammadiani, R. (2026). *Data and code for: How Is Energy Efficiency
> Measured in TinyML? A Systematic Review of Methods and Reporting Practices* (Version 1.0.0)
> [Dataset]. https://github.com/ArghavanMonajemi/How-Is-Energy-Efficiency-Measured-in-TinyML-A-Systematic-Review-of-Methods-and-Reporting-Practices
 
The citation of the article will be added once it is published.
 
## Authors and contact
 
Arghavan Monajemi and Rojiar Pir mohammadiani, University of Kurdistan.
 
Contact: 
- r.pirmohamadiani@uok.ac.ir
- monajemi.am@gmail.com