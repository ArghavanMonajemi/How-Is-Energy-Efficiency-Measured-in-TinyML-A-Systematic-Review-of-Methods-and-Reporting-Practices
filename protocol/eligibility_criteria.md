# Eligibility criteria and screening procedure

Eligibility criteria, definitions and screening rules of the systematic review
*"How Is Energy Efficiency Measured in TinyML? A Systematic Review of Methods and
Reporting Practices"*.

## 1. Inclusion criteria

A paper was included only if it satisfied all of the following:

| # | Criterion |
|---|---|
| IC1 | Published between 2018 and 2025 |
| IC2 | Targets microcontroller-class or ultra-low-power embedded hardware |
| IC3 | Proposes or evaluates a method that improves the energy efficiency of ML inference |
| IC4 | Presents a clearly identifiable optimization technique |
| IC5 | Reports quantitative energy or power metrics |
| IC6 | Uses a valid energy evaluation method (physical measurement or validated hardware simulation) |
| IC7 | Is a full-length, peer-reviewed article written in English |

Screening was deliberately strict: a study was retained only when it clearly met every
criterion, and doubtful cases were excluded.

## 2. Exclusion

Papers failing any inclusion criterion were excluded. The main reasons were:

- non-MCU platforms such as GPUs, desktops, smartphones or edge servers (IC2);
- training-only work, with no inference (IC3);
- proxy-only metrics (MAC counts, FLOPs, latency, parameter counts) without energy or power
  results (IC5);
- insufficient methodological detail to validate the energy evaluation (IC6);
- short papers, posters, tutorials, preprints or other non-peer-reviewed publications (IC7).

## 3. Definitions

**TinyML-class hardware (IC2).** Microcontrollers and ultra-low-power systems-on-chip that
do not run a full operating system such as Linux. Examples: ARM Cortex-M cores, GAP8, K210.
Out of scope: Raspberry Pi-class single-board computers and Jetson-style modules.

**Physical measurement (IC6).** Energy or power measured on fabricated silicon or a
development board.

**Validated hardware simulation (IC6).** An estimate derived from a calibrated hardware
model, such as post-layout simulation, or cycle counts combined with power values from a
silicon implementation.

**Valid energy evaluation (IC6).** The method counted as valid only if the paper gave
enough detail (instrumentation, supply and operating conditions) to assess it.

**Peer-reviewed full paper (IC7).** Journal articles and full conference papers. Preprints,
short papers, posters and tutorials were excluded.

## 4. Screening procedure

| Stage | Procedure |
|---|---|
| Deduplication | Automatic and manual in Zotero: 9,669 records, 3,123 duplicates removed, 6,546 unique records |
| Title and abstract | ASReview active learning, one reviewer. Classifier: support vector machine with TF-IDF features (unigrams and bigrams). Screening stopped after 100 consecutive irrelevant records, a threshold set before screening. Result: 442 records sent to full-text assessment |
| Full-text assessment | 435 of the 442 retrieved (7 not obtainable); each paper checked against IC1 to IC7 |
| Citation expansion | Forward snowballing with ResearchRabbit from the 41 included studies: 1,188 candidates, 58 reports sought, 2 not retrieved, 56 assessed with the same criteria |
| Final corpus | 41 studies from the database search + 5 from snowballing = **46** |

## 5. Reason codes for exclusion at full text

These codes are used in `screening/fulltext_assessment.csv` and match Figure 1 and Table 3
of the manuscript.

| Code | Meaning | Database search (n = 435) | Snowballing (n = 56) |
|---|---|---:|---:|
| `IC2` | Platform not MCU-class | 125 | 24 |
| `IC5_6` | No quantitative energy metric, or invalid or insufficiently described energy evaluation | 243 | 21 |
| `OTHER` | Any other inclusion criterion not met | 26 | 6 |
| `INCLUDED` | Met all criteria | 41 | 5 |

Check: 125 + 243 + 26 + 41 = 435 and 24 + 21 + 6 + 5 = 56.

## 6. Data extraction rules

Data were extracted into a spreadsheet (fields are listed in
`data/codebook.md`). When a study reported several configurations, one result was selected
per metric:

1. If the paper defined an explicit accuracy threshold, the configuration with the lowest
   energy consumption that satisfied it was selected.
2. If no accuracy requirement was specified, the configuration the authors highlighted as
   primary was extracted.
3. If both simulation and physical measurement results were reported, the physical
   hardware measurement was used.

Because tasks, baselines and metrics differ across studies, extracted values are used
descriptively and are not ranked or aggregated.