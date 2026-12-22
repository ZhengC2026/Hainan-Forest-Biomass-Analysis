from pathlib import Path
import json,sys,hashlib
import numpy as np,pandas as pd
from sklearn.model_selection import KFold,GroupKFold
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score,mean_squared_error,mean_absolute_error
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent; O=P/'results';O.mkdir(exist_ok=True)
a=pd.read_excel(P/'raw/Biomass data of 140 sample plots.xlsx');h=pd.read_excel(P/'raw/Biomass data of 64 historical plots.xlsx');t=pd.read_excel(P/'raw/Data of individual trees from 140 sample plots.xlsx')
a.columns=['lon','lat','plot','tree_kg','litter_kg','herb_kg','shrub_kg','total_kg','reported_agb_Mg_ha']
h.columns=['lon','lat','plot','agb_2003','agb_2008','agb_2013','agb_2018','agb_2023']
a['tree_agb_Mg_ha']=a.tree_kg*.1;a['total_layers_Mg_ha']=a.total_kg*.1
a['sum_layers_kg']=a[['tree_kg','litter_kg','herb_kg','shrub_kg']].sum(axis=1)
sumtree=t.groupby(t.columns[0])[t.columns[-1]].sum();a['tree_sum_kg']=a['plot'].map(sumtree)
y=a.tree_agb_Mg_ha.to_numpy();X=np.c_[a.lon*111.32*np.cos(np.deg2rad(a.lat.mean())),a.lat*111.32]
# Approximate local equirectangular distances; not a cartographic projection.
dist=np.sqrt(((X[:,None,:]-X[None,:,:])**2).sum(axis=2));np.fill_diagonal(dist,np.inf)
summary={'n_current':len(a),'n_historical_locations':len(h),'n_historical_records':len(h)*5,'n_tree_records':len(t),'unique_species_latin':int(t[t.columns[3]].nunique()),'missing_current':int(a.isna().sum().sum()),'missing_historical':int(h.isna().sum().sum()),'duplicate_current_ids':int(a['plot'].duplicated().sum()),'duplicate_current_coordinates':int(a[['lon','lat']].duplicated().sum()),'tree_units_match_max_abs':float(abs(a.reported_agb_Mg_ha-a.tree_agb_Mg_ha).max()),'total_layers_sum_max_abs_kg':float(abs(a.total_kg-a.sum_layers_kg).max()),'individual_sum_vs_plot_tree_max_abs_kg':float(abs(a.tree_sum_kg-a.tree_kg).max()),'tree_agb_mean':float(y.mean()),'tree_agb_sd':float(y.std(ddof=1)),'tree_agb_min':float(y.min()),'tree_agb_max':float(y.max()),'total_layer_agb_mean':float(a.total_layers_Mg_ha.mean()),'nearest_neighbor_median_km':float(np.median(dist.min(axis=1))),'nearest_neighbor_min_km':float(dist.min()),'current_coordinate_bounds':[float(a.lon.min()),float(a.lon.max()),float(a.lat.min()),float(a.lat.max())]}
# Historical observations are retained separately; no assumed date assigned to the 140 plots.
annual=[]
for year in [2003,2008,2013,2018,2023]:
 v=h[f'agb_{year}'];annual.append({'year':year,'n':len(v),'mean':v.mean(),'sd':v.std(),'median':v.median(),'min':v.min(),'max':v.max()})
annual=pd.DataFrame(annual);annual.to_csv(O/'historical_summary.csv',index=False)
change=h.agb_2023-h.agb_2003
rng=np.random.default_rng(2026);boot=np.array([rng.choice(change,len(change),replace=True).mean() for _ in range(10000)])
summary.update({'historical_mean_change_2003_2023':float(change.mean()),'historical_mean_change_bootstrap_95CI':np.quantile(boot,[.025,.975]).tolist(),'historical_percent_change_in_sample_mean':float((h.agb_2023.mean()/h.agb_2003.mean()-1)*100),'historical_increased_count':int((change>0).sum()),'bootstrap_caveat':'Plot-resampling descriptive interval assumes independent locations; not spatially adjusted, not park-wide inference.'})
models={'Training mean':lambda:DummyRegressor(),'Coordinate ridge':lambda:make_pipeline(StandardScaler(),Ridge(alpha=1.0)),'Coordinate kNN':lambda:KNeighborsRegressor(n_neighbors=5,weights='distance'),'Coordinate random forest':lambda:RandomForestRegressor(n_estimators=300,min_samples_leaf=5,max_features=1.0,random_state=2026,n_jobs=2)}
rows=[];predrows=[];foldrows=[]
def evaluate(name,splits,block=None):
 splits=list(splits)
 for m,build in models.items():
  pred=np.empty(len(y)); ns=[]
  for fold,(tr,te) in enumerate(splits):
   est=build();est.fit(X[tr],y[tr]);pred[te]=est.predict(X[te]);nearest=dist[np.ix_(te,tr)].min(axis=1)
   foldrows.append({'design':name,'model':m,'fold':fold,'train_n':len(tr),'test_n':len(te),'test_train_nearest_km_median':np.median(nearest),'test_train_nearest_km_min':nearest.min()})
   for i,p,n in zip(te,pred[te],nearest):predrows.append({'design':name,'model':m,'plot':int(a.iloc[i]['plot']),'observed':y[i],'predicted':p,'fold':fold,'nearest_train_km':n})
  rows.append({'design':name,'model':m,'n':len(y),'r2_pooled_oof':r2_score(y,pred),'rmse_Mg_ha':np.sqrt(mean_squared_error(y,pred)),'mae_Mg_ha':mean_absolute_error(y,pred),'bias_pred_minus_obs':np.mean(pred-y)})
evaluate('Random five-fold',KFold(5,shuffle=True,random_state=2026).split(X))
for size in [5,10,20]:
 bins=np.floor((X-X.min(axis=0))/size).astype(int);groups=np.array([f'{i}_{j}' for i,j in bins]);a[f'block_{size}km']=groups
 if len(set(groups))>=5:evaluate(f'Spatial blocks {size} km',GroupKFold(5).split(X,y,groups))
# Buffered 10-km block test: remove training observations within 1 km of any test point.
bins=np.floor((X-X.min(axis=0))/10).astype(int);groups=np.array([f'{i}_{j}' for i,j in bins])
buffered=[]
for tr,te in GroupKFold(5).split(X,y,groups):
 tr=tr[dist[np.ix_(tr,te)].min(axis=1)>=1.0]
 if len(tr)<5:raise ValueError('Insufficient training plots after buffer')
 buffered.append((tr,te))
evaluate('Spatial blocks 10 km plus 1 km buffer',buffered)
# Spatial autocorrelation diagnostic: symmetric binary 5-nearest-neighbour graph.
W=np.zeros((len(y),len(y))); inds=np.argsort(dist,axis=1)[:,:5]
for i,js in enumerate(inds):W[i,js]=1
W=np.maximum(W,W.T);np.fill_diagonal(W,0)
def moran(v):
 z=v-v.mean();return float(len(v)/W.sum()*(z@W@z)/(z@z))
I=moran(y);perm=np.array([moran(rng.permutation(y)) for _ in range(9999)])
summary['moran_I_symmetric_5nn']=I;summary['moran_permutation_p_upper']=(int((perm>=I).sum())+1)/10000
summary['moran_permutations']=9999
# Historical changes remain paired by location; also report a cluster bootstrap sensitivity.
HX=np.c_[h.lon*111.32*np.cos(np.deg2rad(h.lat.mean())),h.lat*111.32]
HB=np.floor((HX-HX.min(axis=0))/10).astype(int);HG=np.array([f'{i}_{j}' for i,j in HB]);ug=np.unique(HG)
cb=[]
for _ in range(10000):
 chosen=rng.choice(ug,len(ug),replace=True);v=np.concatenate([change.to_numpy()[HG==g] for g in chosen]);cb.append(v.mean())
summary['historical_spatial_cluster_count_10km']=len(ug);summary['historical_change_cluster_bootstrap_95CI']=np.quantile(cb,[.025,.975]).tolist()
summary['historical_zero_counts']={str(yr):int((h[f'agb_{yr}']==0).sum()) for yr in [2003,2008,2013,2018,2023]}
summary['current_total_layer_increment_mean']=float((a.total_layers_Mg_ha-a.tree_agb_Mg_ha).mean())
summary['current_plots_agb_above_600']=int((y>600).sum())
summary['historical_excluding_zero_2003_n']=int((h.agb_2003>0).sum())
v=h[h.agb_2003>0]
summary['historical_change_excluding_zero_2003']=float((v.agb_2023-v.agb_2003).mean())
summary['tree_agb_median']=float(a.tree_agb_Mg_ha.median())
summary['total_layers_exceeds_tree_percent']=float((a.total_layers_Mg_ha.mean()/a.tree_agb_Mg_ha.mean()-1)*100)
summary['validation_scope']='Coordinate-only controls, not remote-sensing models. 5/10 km blocks have no enforced gap; the buffered 10 km design removes training plots within 1 km of a test plot.'
pd.DataFrame(rows).to_csv(O/'coordinate_control_metrics.csv',index=False);pd.DataFrame(predrows).to_csv(O/'coordinate_control_predictions.csv',index=False);pd.DataFrame(foldrows).to_csv(O/'fold_separation.csv',index=False)
a.to_csv(O/'audited_140_plots.csv',index=False);h.to_csv(O/'historical_64_plots.csv',index=False)
(O/'audit.json').write_text(json.dumps(summary,indent=2))
fig,axs=plt.subplots(1,2,figsize=(10,4));s=axs[0].scatter(a.lon,a.lat,c=y,cmap='viridis',s=23);axs[0].set(xlabel='Longitude (degrees)',ylabel='Latitude (degrees)',title='140 public field plots');fig.colorbar(s,ax=axs[0],label='Tree-layer AGB (Mg/ha)');axs[1].hist(y,bins=14,color='#196f70',edgecolor='white');axs[1].set(xlabel='Tree-layer AGB (Mg/ha)',ylabel='Plot count',title='Observed biomass distribution');fig.tight_layout();fig.savefig(O/'plot_coverage.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4));
for _,r in h.iterrows():ax.plot([2003,2008,2013,2018,2023],r.iloc[3:].to_numpy(dtype=float),color='#83aaa0',alpha=.18,lw=.8)
ax.plot(annual.year,annual['mean'],color='#153f43',marker='o',lw=2.5,label='Mean of 64 locations');ax.set(xlabel='Year',ylabel='Reported AGB (Mg/ha)',title='Historical plot trajectories');ax.legend();fig.tight_layout();fig.savefig(O/'historical_trajectories.png',dpi=180);plt.close(fig)
versions={'python':sys.version,'numpy':np.__version__,'pandas':pd.__version__};import sklearn;versions['sklearn']=sklearn.__version__
(O/'environment.json').write_text(json.dumps(versions,indent=2));(O/'raw_sha256.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (P/'raw').glob('*.xlsx')},indent=2))
print(json.dumps(summary,indent=2));print(pd.DataFrame(rows).to_string(index=False));print(annual.to_string(index=False))
