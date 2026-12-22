# Data dictionary

## Source workbooks
1. Biomass data of 140 sample plots.xlsx: longitude, latitude, plot identifier, tree/litter/herb/shrub mass (kg per 100 m²), combined mass, and a supplied biomass-density column.
2. Biomass data of 64 historical plots.xlsx: longitude, latitude, plot identifier and reported AGB density (Mg/ha) for 2003, 2008, 2013, 2018 and 2023.
3. Data of individual trees from 140 sample plots.xlsx: plot/tree identifiers, species labels, DBH (cm), tree height and crown dimensions (m), and source-estimated tree biomass (kg).

## audited_140_plots.csv
- lon, lat: source longitude/latitude in degrees.
- plot: source plot identifier.
- tree_kg, litter_kg, herb_kg, shrub_kg: layer masses per 100 m² plot.
- total_kg: source combined layer mass.
- reported_agb_Mg_ha: source density column, numerically equal to the tree-layer conversion.
- tree_agb_Mg_ha: tree_kg × 0.1; primary predictive response.
- total_layers_Mg_ha: total_kg × 0.1; arithmetic combined-layer density, not a standardised carbon-pool definition.
- sum_layers_kg: computed sum of the four layer masses.
- tree_sum_kg: sum of source individual-tree biomass by plot.
- block_5km, block_10km, block_20km: approximate local-distance block labels. The 20 km model is not evaluated because fewer than five occupied groups are available.

## Prediction and metric files
- coordinate_control_predictions.csv: design, model, plot, observed and predicted tree-layer AGB (Mg/ha), fold, nearest training distance (km). One out-of-fold prediction per plot per model/design.
- coordinate_control_metrics.csv: pooled R², RMSE, MAE and bias across all 140 predictions for each model/design. Error quantities are Mg/ha. Bias = prediction minus observation.
- fold_separation.csv: training/test counts and minimum/median nearest training distances per fold and model.
- forest_seed_sensitivity.csv: fixed-fold forest runs for seeds 2026–2030; values quantify forest stochastic variation, not spatial-partition confidence.
- buffered_forest_error_by_biomass.csv: buffered forest errors for observed AGB bands below 200, 200 to below 400, and at least 400 Mg/ha.

## Historical files
- historical_64_plots.csv: coordinates, identifiers and source agb_YEAR values (Mg/ha).
- historical_summary.csv: per-year n, mean, SD, median and range for the 64 locations.
- audit.json: record checks, component reconciliation, spatial statistics and historical changes with conditional bootstrap intervals.

## Figures
plot_coverage.png, validation_comparison.png, buffered_residual_diagnostics.png and historical_trajectories.png correspond to the four main manuscript figures. Supplementary_Figure_S1_Workflow.png describes the implemented workflow.
