# Search strings

Exact queries used for the database searches of the systematic review
*"How Is Energy Efficiency Measured in TinyML? A Systematic Review of Methods and
Reporting Practices"*.


## Summary

| Database | Run date | Query field scope | Records retrieved |
|---|---|---|---:|
| Scopus | 2026-05-26 | `TITLE-ABS-KEY` (title, abstract, keywords) | 2,635 |
| Web of Science | 2026-05-28 | `TS=` (Topic: title, abstract, keywords) | 2,503 |
| IEEE Xplore | 2026-05-26 | All Metadata (full-text and metadata search) | 2,295 |
| ACM Digital Library | 2026-05-26 | Default search (title, abstract, full text, and metadata) | 2,236 |
| **Total** | | | **9,669** |

- Search window: publications from 2018 to 2025.
- All records were exported and merged in Zotero. Duplicate removal (automatic and manual)
  removed 3,123 records, leaving 6,546 unique records for screening.
- Counts reflect the database contents on the run dates. Re-running the queries later will
  return different numbers.

## Concept structure

The query combines three concept groups with `AND`. Terms inside a group are joined with
`OR`. A trailing `*` is a wildcard.

| Concept | Terms |
|---|---|
| Hardware | `"TinyML"`, `"microcontroller*"`, `"MCU*"`, `"ultra-low-power"`, `"embedded device*"` |
| Machine learning | `"machine learning"`, `"deep learning"`, `"neural network*"`, `"DNN*"`, `"CNN*"` |
| Energy | `"energy efficien*"`, `"power consumption"`, `"low power"`, `"energy minimization"`, `"hardware-aware"` |

Technique-specific terms (quantization, pruning, compression) were intentionally left out
so that retrieval is not biased toward particular optimization methods.

## Core string (database-neutral form)

```
("TinyML" OR "microcontroller*" OR "MCU*" OR "ultra-low-power" OR "embedded device*")
AND ("machine learning" OR "deep learning" OR "neural network*" OR "DNN*" OR "CNN*")
AND ("energy efficien*" OR "power consumption" OR "low power" OR "energy minimization" OR "hardware-aware")
```

## Per-database queries

### Scopus
- Run date: 2026-05-26
- Field: `TITLE-ABS-KEY`

```
TITLE-ABS-KEY ( ( "TinyML" OR "microcontroller*" OR "MCU*" OR "ultra-low-power" OR "embedded device*" ) AND ( "machine learning" OR "deep learning" OR "neural network*" OR "DNN*" OR "CNN*" ) AND ( "energy efficien*" OR "power consumption" OR "low power" OR "energy minimization" OR "hardware-aware" ) )
```

### Web of Science
- Run date: 2026-05-28
- Field: `TS=` (Topic)

```
TS=(("TinyML" OR "microcontroller*" OR "MCU*" OR "ultra-low-power" OR "embedded device*") AND ("machine learning" OR "deep learning" OR "neural network*" OR "DNN*" OR "CNN*") AND ("energy efficien*" OR "power consumption" OR "low power" OR "energy minimization" OR "hardware-aware"))
```

### IEEE Xplore
- Run date: 2026-05-26
- Field: All Metadata

```
("TinyML" OR "microcontroller*" OR "MCU*" OR "ultra-low-power" OR "embedded device*") AND ("machine learning" OR "deep learning" OR "neural network*" OR "DNN*" OR "CNN*") AND ("energy efficien*" OR "power consumption" OR "low power" OR "energy minimization" OR "hardware-aware")
```

### ACM Digital Library
- Run date: 2026-05-26
- Field: Default search

```
("TinyML" OR "microcontroller*" OR "MCU*" OR "ultra-low-power" OR "embedded device*") AND ("machine learning" OR "deep learning" OR "neural network*" OR "DNN*" OR "CNN*") AND ("energy efficien*" OR "power consumption" OR "low power" OR "energy minimization" OR "hardware-aware")
```

## Citation expansion (forward snowballing)

- Tool: ResearchRabbit
- Seeds: the 41 studies retained from the database search
- Direction: forward citations only (papers citing a seed)
- Run date: 2026-06-14
- Result: 1,188 candidate papers. After removing duplicates and records that were clearly
  irrelevant on title and abstract (1,130 in total), 58 reports were sought; 2 could not be
  retrieved and 56 were assessed at full text, yielding 5 additional studies.

