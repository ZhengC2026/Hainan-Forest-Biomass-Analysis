# Hainan reviewer data and results

This package contains the public source data and computed outputs supporting the revised manuscript **Reproducible Biomass Reference Data and Spatial Validation for Tropical Forest Monitoring in Hainan**.

## Contents
- raw/: three unmodified source Excel workbooks: 140 field plots, 64 historical locations with five dates, and 4,732 individual-tree records.
- results/: audited data, historical summaries, every out-of-fold prediction, performance metrics, error diagnostics, five-seed sensitivity results, manuscript figures, source checksums and executed software versions.
- Python scripts: the numerical analysis, diagnostic analysis, final figures, workflow, and independent numerical verification.
- DATA_DICTIONARY.md: definitions, units and interpretation of the principal fields.

## Data citation and licence
Qiu, Zixuan and Ling, Qingping. Spatial and Temporal Evolution of Tropical Rainforest Biomass in Hainan Based on Multi-modal Temporal Remote Sensing Data Fusion. Figshare, version 2. https://doi.org/10.6084/m9.figshare.29149736.v2
Related article: Liu et al. (2026), Forests 17(1), 85. https://doi.org/10.3390/f17010085
Source data accessed 16 November 2026. The source spreadsheets are distributed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); attribution is required. Original source spreadsheets are unchanged; processed records, scripts and figures are derived reanalysis. No endorsement by the original data creators is implied.

## Reproduce
Use Python and install requirements.txt. Open a terminal in this extracted folder:

    python -m pip install -r requirements.txt
    python analyze.py
    python diagnostics.py
    python make_workflow.py
    python make_final_figures.py
    python verify_results.py

For faster execution, OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1 can be set before running. The final verification checks reported metrics against saved predictions, fold consistency, the spatial exclusion buffer, forest-seed agreement and historical change. Numerical differences at floating-point precision may occur between environments.

## Interpretation
The primary predictive response is tree-layer AGB density, not the combined tree, litter, herb and shrub sum. Historical component equivalence and exact field measurement dates are not independently verified. The two datasets are analysed separately; the 320 historical values are repeated records at 64 locations, not 320 independent spatial samples.

Predictive controls use coordinates only. They are not satellite-fusion or GNN models. The buffered 10 km block design removes training plots within 1 km of test plots; unbuffered blocks do not guarantee a gap. Historical bootstrap intervals are descriptive conditional resampling intervals, not park-wide population bounds. No park-wide carbon stock or causal conservation effect is estimated.

The package is a research-data supplement. Author-facing revision instructions and editorial correspondence are not included.
