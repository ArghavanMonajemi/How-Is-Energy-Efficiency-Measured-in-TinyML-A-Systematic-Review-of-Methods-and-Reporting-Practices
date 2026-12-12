
import pandas as pd
import numpy as np
import re
from collections import Counter
from pathlib import Path

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------
# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Input and output directories
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "analysis" / "results"

# File paths
INPUT_FILE = DATA_DIR / "new_extracted_data.xlsx"
OUTPUT_FILE = RESULTS_DIR / "generated_results_statistics.xlsx"

# Create output directory if necessary
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOAD AND CLEAN DATA
# --------------------------------------------------

df = pd.read_excel(INPUT_FILE, sheet_name="Sheet1")

# Remove completely empty rows and rows without an ID
df = df.dropna(how="all")
df = df.dropna(subset=["id"])

# Convert year to numeric
df["year"] = pd.to_numeric(df["year"], errors="coerce")

# Year groups
def get_year_range(year):
    if pd.isna(year):
        return "Unknown"
    if 2018 <= year <= 2020:
        return "2018-2020"
    elif 2021 <= year <= 2023:
        return "2021-2023"
    elif 2024 <= year <= 2025:
        return "2024-2025"
    return "Other"

df["year range"] = df["year"].apply(get_year_range)

PHASES = ["2018-2020", "2021-2023", "2024-2025"]

# Group labels. NOTE: the data uses the non-breaking hyphen U+2011 in
# "Co-Design", so the label must use the same character.
G_ALGO = "Algorithmic and Model-Level Optimizations"
G_HW   = "Hardware\u2013Software Co\u2011Design and Acceleration"
G_SYS  = "System and Runtime Optimizations"
GROUPS = [G_ALGO, G_HW, G_SYS]

# Optimization category -> group (used for every group-level table)
CATEGORY_TO_GROUP = {
    "Architecture Design": G_ALGO,
    "Quantization": G_ALGO,
    "Pruning / Sparsity": G_ALGO,
    "Neural Architecture Search (NAS)": G_ALGO,
    "Hardware\u2013Software Co\u2011Design": G_HW,
    "System / Runtime Optimization": G_SYS,
    "Embedded ML Framework / Runtime Optimization": G_SYS,
}


# Helper function for semicolon-separated categories
def split_categories(value):
    if pd.isna(value):
        return []
    value = str(value).strip()
    if value.lower() in ["", "na", "n/a", "not reported"]:
        return []
    return [x.strip() for x in value.split(";") if x.strip()]

# Helper for counts and percentages
def distribution(series, name, count_name="count"):
    counts = series.dropna().astype(str).value_counts()
    result = counts.rename(count_name).reset_index()
    result.columns = [name, count_name]
    result["percent"] = (
        result[count_name] / len(df) * 100
    ).round(2)
    return result


# --------------------------------------------------
# 3. YEAR DISTRIBUTION
# --------------------------------------------------

year_distribution = (
    df["year"].dropna()
    .value_counts()
    .sort_index()
    .rename("count")
    .reset_index()
)

year_distribution.columns = ["year", "count"]

year_distribution["percent"] = (
    year_distribution["count"] / len(df) * 100
).round(2)


# --------------------------------------------------
# 4. PRIMARY OPTIMIZATION CATEGORY
# --------------------------------------------------

def check_labels(series, allowed, column):
    """Stop with a clear message if a hand-assigned label is missing or misspelled."""
    bad = sorted(set(series.dropna().astype(str)) - set(allowed))
    if bad or series.isna().any():
        raise ValueError(f"Unexpected/missing values in '{column}': {bad}")


def to_groups(*values):
    """Map one or more category strings to the set of optimization groups.
    Raises on unknown categories so new labels are never silently dropped."""
    groups = set()
    for value in values:
        for category in split_categories(value):
            if category not in CATEGORY_TO_GROUP:
                raise ValueError(f"Unknown optimization category: {category!r}")
            groups.add(CATEGORY_TO_GROUP[category])
    return groups

primary_group = df["primary optimization category"].apply(
    lambda v: next(iter(to_groups(v)))
)

primary_phase = (
    pd.crosstab(df["year range"], primary_group)
    .reindex(index=PHASES, columns=[G_ALGO, G_SYS, G_HW], fill_value=0)
    .stack()
    .reset_index()
)
primary_phase.columns = [
    "year range", "primary optimization category", "count"
]
# The reference sheet spells this one label with a non-breaking hyphen
primary_phase["primary optimization category"] = primary_phase[
    "primary optimization category"
].replace({G_ALGO: G_ALGO.replace("-", "\u2011")})

# Detailed primary category distribution by phase
primary_exploded = df[
    ["year range", "primary optimization category"]
].copy()

primary_exploded["category"] = primary_exploded[
    "primary optimization category"
].apply(split_categories)

primary_exploded = primary_exploded.explode("category", ignore_index=True)

detailed_primary = pd.crosstab(
    primary_exploded["category"],
    primary_exploded["year range"]
).reindex(columns=PHASES, fill_value=0)

detailed_primary = detailed_primary.reset_index()
detailed_primary.columns = [
    "Primary Optimization Category"
] + PHASES


# --------------------------------------------------
# 5. SECONDARY OPTIMIZATION CATEGORY
# --------------------------------------------------

secondary = df[
    ["year range", "Secondry optimization category"]
].copy()

secondary["category"] = secondary[
    "Secondry optimization category"
].apply(split_categories)

secondary = secondary.explode("category", ignore_index=True)

detailed_secondary = pd.crosstab(
    secondary["category"],
    secondary["year range"]
).reindex(columns=PHASES, fill_value=0)

detailed_secondary = detailed_secondary.reset_index()

detailed_secondary.columns = [
    "Secondary optimization category"
] + PHASES


# --------------------------------------------------
# 6. TOTAL OPTIMIZATION CATEGORY
# --------------------------------------------------

all_optimization = []

for _, row in df.iterrows():
    categories = set(
        split_categories(row["primary optimization category"])
        + split_categories(row["Secondry optimization category"])
    )

    for category in categories:
        all_optimization.append({
            "year range": row["year range"],
            "category": category
        })

all_opt_df = pd.DataFrame(all_optimization)

detailed_total = pd.crosstab(
    all_opt_df["category"],
    all_opt_df["year range"]
).reindex(columns=PHASES, fill_value=0)

detailed_total = detailed_total.reset_index()

detailed_total.columns = [
    "Secondary optimization category"
] + PHASES


# --------------------------------------------------
# 7. OPTIMIZATION GROUP COMBINATIONS
# --------------------------------------------------

def classify_optimization(row):
    """Group combination from the primary + secondary category columns only.
    (Free text in 'specific optimization method' must NOT be keyword-matched:
    words like 'system' or 'hardware' appear in descriptions.)"""
    groups = to_groups(
        row["primary optimization category"],
        row["Secondry optimization category"],
    )
    ordered = [g for g in GROUPS if g in groups]
    return "; ".join(ordered) if ordered else "Unclassified"


df["optimization_group_combo"] = df.apply(classify_optimization, axis=1)

COMBO_ORDER = [
    G_HW,
    G_ALGO,
    G_SYS,
    f"{G_ALGO}; {G_SYS}",
    f"{G_HW}; {G_SYS}",
    f"{G_ALGO}; {G_HW}",
    f"{G_ALGO}; {G_HW}; {G_SYS}",
]

combo_count = (
    df["optimization_group_combo"]
    .value_counts()
    .rename_axis("optimization_group_combo")
    .reset_index(name="paper_count")
)
combo_count["_o"] = combo_count["optimization_group_combo"].map(
    {c: i for i, c in enumerate(COMBO_ORDER)}
)
combo_count = (
    combo_count.sort_values(["paper_count", "_o"], ascending=[False, True])
    .drop(columns="_o")
    .reset_index(drop=True)
)

combo_year = (
    df.groupby(["year range", "optimization_group_combo"])
    .size()
    .reset_index(name="paper_count")
    .rename(columns={"year range": "year_range"})
)
combo_year = combo_year[combo_year["year_range"].isin(PHASES)]

# Exact-combination matrix: phase x group combination
combo_matrix = (
    pd.crosstab(df["year range"], df["optimization_group_combo"])
    .reindex(index=PHASES, columns=COMBO_ORDER, fill_value=0)
    .reset_index()
)


# --------------------------------------------------
# 8. HARDWARE DISTRIBUTION BY YEAR
# --------------------------------------------------

# Drop the board/chip detail in parentheses, keep the platform class
df["Target Hardware (platform)"] = (
    df["Target Hardware"].astype(str)
    .str.replace(r"\s*\(.*$", "", regex=True)
    .str.strip()
)

hardware_year = pd.crosstab(
    df["Target Hardware (platform)"],
    df["year range"]
).reindex(columns=PHASES, fill_value=0)

hardware_year = hardware_year.reset_index()
hardware_year.columns = ["Target Hardware"] + PHASES


# --------------------------------------------------
# 9. OPTIMIZATION CATEGORY DISTRIBUTION
# --------------------------------------------------

optimization_categories = distribution(
    df["primary optimization category"],
    "primary optimization category"
)


# --------------------------------------------------
# 10. HARDWARE CLASS DISTRIBUTION
# --------------------------------------------------

hardware_classes = distribution(
    df["Hardware Class"],
    "Hardware Class"
)


# --------------------------------------------------
# 11. HARDWARE FAMILY DISTRIBUTION
# --------------------------------------------------

# A paper can belong to several hardware families -> explode, don't elif.
family_long = df[["id", "title", "hardware families"]].copy()
family_long["family"] = family_long["hardware families"].apply(
    lambda v: [x.strip() for x in str(v).split(";") if x.strip()]
)
family_long = family_long.explode("family", ignore_index=True)

FAMILY_ORDER = [
    "RISC-V Parallel Ultra-Low-Power (PULP) Family",
    "STMicroelectronics Cortex-M Series",
    "Wireless-Enabled General-Purpose MCUs",
    "Specialized and Hybrid Architectures",
]

check_labels(family_long["family"], FAMILY_ORDER, "hardware families")

hardware_family_stats = (
    family_long.groupby("family")
    .agg(
        Papers=("title", lambda x: ", ".join(f"[{str(v)}]" for v in x)),
        count=("id", "count"),
    )
    .reindex(FAMILY_ORDER)
    .reset_index()
)
hardware_family_stats.columns = ["Category", "Papers", "count"]


# --------------------------------------------------
# 12. ENERGY AND POWER METRICS
# --------------------------------------------------

energy_metrics = (
    df["energy power metric"]
    .dropna()
    .value_counts()
    .rename_axis("metrics")
    .reset_index(name="count")
)

energy_metrics["metric_category"] = "Unclassified"

def metric_category(value):

    value = str(value).lower()

    if "energy" in value and "efficiency" not in value:
        return "Energy"

    elif "power" in value:
        return "Power"

    elif "latency" in value or "time" in value:
        return "Time"

    elif "throughput" in value:
        return "Throughput"

    elif "efficiency" in value:
        return "Efficiency"

    elif "lifetime" in value:
        return "Lifetime"

    return "Other"

energy_metrics["metric_category"] = (
    energy_metrics["metrics"].apply(metric_category)
)

energy_metrics["observed_values"] = ""

# Include original values for traceability
for i, metric in energy_metrics.iterrows():
    matching = df[
        df["energy power metric"].astype(str)
        == metric["metrics"]
    ]

    energy_metrics.at[i, "observed_values"] = "; ".join(
        matching["energy power values"].dropna().astype(str)
    )


# --------------------------------------------------
# 13. ML ARCHITECTURE DISTRIBUTION
# --------------------------------------------------

CNN    = "Convolutional Neural Networks (1D, 2D CNN, EEGNet, MobileNet, YOLO variants, NAS-generated CNNs)"
TRANS  = "Transformer-based (ViT, EEGformer, Llama2-style)"
BIN    = "Binary/Ternary Neural Networks (Fully binarized models, Ternary weight networks)"
CLASS  = "Classical Machine Learning(SVM, kNN, LDA, Logistic Regression, Decision Trees, Random Forest, XGBoost, Riemannian classifiers)"
HYBRID = "Hybrid (TCN, CRNN, etc.)"
ML_ARCH_ORDER = [CNN, TRANS, BIN, CLASS,
                 "Hyperdimensional Computing", HYBRID,
                 "State-Space Models (Mamba, S4, DSS, Hyena, MambaOut / LiMO)"]

# Categories are assigned by hand in extracted_data.xlsx (column "ML architecture category")
check_labels(df["ML architecture category"], ML_ARCH_ORDER, "ML architecture category")

architecture_stats = (
    df.groupby("ML architecture category")
    .agg(
        paper_count=("id", "count"),
        papers=("title", lambda x: ", ".join(f"[{str(v)}]" for v in x)),
    )
    .reindex(ML_ARCH_ORDER)
    .reset_index()
    .rename(columns={"ML architecture category": "ML architecture"})
)


# --------------------------------------------------
# 14. PRECISION DISTRIBUTION
# --------------------------------------------------

PRECISION_ORDER = ["INT8", "Ternary", "INT16", "Binary (weights and activations)",
                   "FP32", "INT4", "FP16", "Mixed Precision", "Not Specified"]

# Categories are assigned by hand in extracted_data.xlsx (column "precision category")
check_labels(df["precision category"], PRECISION_ORDER, "precision category")

precision_stats = (
    df.groupby("precision category")
    .agg(
        **{"paper count": ("id", "count")},
        papers=("title", lambda x: ", ".join(f"[{str(v)}]" for v in x)),
    )
    .reindex(PRECISION_ORDER)
    .dropna()
    .astype({"paper count": int})
    .reset_index()
    .rename(columns={"precision category": "precision"})
)


# --------------------------------------------------
# 15. MEMORY MODEL DISTRIBUTION
# --------------------------------------------------

memory_models = df[
    [
        "Memory Footprint",
        "Model Size or Params",
        "precision",
        "title"
    ]
].copy()

memory_models.columns = [
    "Flash + RAM total memory",
    "Parameter Range",
    "precision",
    "paper"
]

# Keep original reported values rather than estimating
# missing model sizes or memory measurements.


# --------------------------------------------------
# 16. MEMORY FOOTPRINT DISTRIBUTION
# --------------------------------------------------

def memory_to_kb(value):

    if pd.isna(value):
        return np.nan

    value = str(value).strip()

    if value.lower() in [
        "not reported", "na", "n/a", ""
    ]:
        return np.nan

    # Extract the first numeric value and its unit
    match = re.search(
        r"([\d.]+)\s*(kb|kB|mb|MB)",
        value
    )

    if not match:
        return np.nan

    number = float(match.group(1))
    unit = match.group(2).lower()

    if unit == "mb":
        return number * 1024

    return number


memory_kb = df["Memory Footprint"].apply(memory_to_kb)

def memory_range(value):

    if pd.isna(value):
        return "Not reported"

    if value < 50:
        return "<50 kB"
    elif value <= 100:
        return "50–100 kB"
    elif value <= 300:
        return "100–300 kB"
    elif value <= 500:
        return "300–500 kB"
    return ">500 kB"


memory_distribution = (
    memory_kb.apply(memory_range)
    .value_counts()
    .reindex([
        "<50 kB",
        "50–100 kB",
        "100–300 kB",
        "300–500 kB",
        ">500 kB",
        "Not reported"
    ], fill_value=0)
    .rename_axis("Memory Range")
    .reset_index(name="Count")
)


# --------------------------------------------------
# 17. MEASUREMENT TYPES
# --------------------------------------------------

measurement_stats = distribution(
    df["measurement type"],
    "measurement type"
)


# --------------------------------------------------
# 18. EXPORT ALL SHEETS TO ONE EXCEL WORKBOOK
# --------------------------------------------------

sheets = {
    "year_distribution": year_distribution,
    "primary category-phase": primary_phase,
    "detailed primary in phase": detailed_primary,
    "detailed secondary op tech": detailed_secondary,
    "detailed total op cat": detailed_total,
    "combo count": combo_count,
    "combo count by year": combo_year,
    "combo combo": combo_matrix,
    "hardware-year": hardware_year,
    "optimization_categories": optimization_categories,
    "hardware_classes": hardware_classes,
    "hardware family": hardware_family_stats,
    "energy metric": energy_metrics,
    "Architecture Type countsML arch": architecture_stats,
    "Precision Distribution": precision_stats,
    "Memory model Distribution": memory_models,
    "Memory Footprint Distribution": memory_distribution,
    "measurement_types": measurement_stats
}

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    for sheet_name, data in sheets.items():

        data.to_excel(
            writer,
            sheet_name=sheet_name,
            index=False
        )

        # Format worksheet columns
        worksheet = writer.sheets[sheet_name]

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for column in worksheet.columns:

            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            worksheet.column_dimensions[
                column[0].column_letter
            ].width = min(max_length + 3, 60)

print("Statistics successfully exported!")
print(f"Output file: {OUTPUT_FILE}")
print(f"Number of papers: {len(df)}")
print(f"Number of worksheets: {len(sheets)}")