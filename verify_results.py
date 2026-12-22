from pathlib import Path
import json
import numpy as np,pandas as pd
from sklearn.metrics import r2_score,mean_squared_error,mean_absolute_error
R=Path(__file__).resolve().parent/'results'
p=pd.read_csv(R/'coordinate_control_predictions.csv',float_precision='round_trip');m=pd.read_csv(R/'coordinate_control_metrics.csv',float_precision='round_trip')
for _,r in m.iterrows():
 z=p[(p.design==r.design)&(p.model==r.model)]
 assert len(z)==140 and z['plot'].nunique()==140
 assert abs(r2_score(z.observed,z.predicted)-r.r2_pooled_oof)<1e-12
 assert abs(np.sqrt(mean_squared_error(z.observed,z.predicted))-r.rmse_Mg_ha)<1e-10
 assert abs(mean_absolute_error(z.observed,z.predicted)-r.mae_Mg_ha)<1e-10
 assert abs((z.predicted-z.observed).mean()-r.bias_pred_minus_obs)<1e-10
 if 'buffer' in r.design:assert z.nearest_train_km.min()>=1
for design,z in p.groupby('design'):
 folds=z.pivot(index='plot',columns='model',values='fold');assert folds.nunique(axis=1).eq(1).all()
q=pd.read_csv(R/'forest_seed_sensitivity.csv',float_precision='round_trip')
for _,r in q[q.forest_seed==2026].iterrows():
 z=m[(m.design==r.design)&(m.model=='Coordinate random forest')].iloc[0];assert abs(r.r2-z.r2_pooled_oof)<1e-12
h=pd.read_csv(R/'historical_64_plots.csv',float_precision='round_trip');s=json.loads((R/'audit.json').read_text());assert abs((h.agb_2023-h.agb_2003).mean()-s['historical_mean_change_2003_2023'])<1e-10
msg='PASS: 16 metric rows agree with 2,240 saved out-of-fold predictions; all test plots unique within each comparison; model fold memberships match; buffered separation >= 1 km; seed-2026 controls reproduce primary forest results; historical mean change reconciles.'
(R/'validation_checks.txt').write_text(msg+'\n');print(msg)
