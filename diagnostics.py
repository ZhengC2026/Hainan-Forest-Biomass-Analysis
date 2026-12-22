from pathlib import Path
import numpy as np,pandas as pd,json
from sklearn.model_selection import KFold,GroupKFold
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score,mean_squared_error,mean_absolute_error
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;R=P/'results';a=pd.read_csv(R/'audited_140_plots.csv',float_precision='round_trip');d=pd.read_csv(R/'coordinate_control_predictions.csv',float_precision='round_trip');y=a.tree_agb_Mg_ha.to_numpy();X=np.c_[a.lon*111.32*np.cos(np.deg2rad(a.lat.mean())),a.lat*111.32];D=np.sqrt(((X[:,None]-X[None,:])**2).sum(axis=2));np.fill_diagonal(D,np.inf)
# Fixed primary result remains unchanged. These repeats vary forest RNG only on the same folds.
folds={};folds['Random five-fold']=list(KFold(5,shuffle=True,random_state=2026).split(X));b=np.floor((X-X.min(axis=0))/10).astype(int);g=np.array([f'{i}_{j}' for i,j in b]);folds['Spatial blocks 10 km']=list(GroupKFold(5).split(X,y,g));folds['Spatial blocks 10 km plus 1 km buffer']=[(tr[D[np.ix_(tr,te)].min(axis=1)>=1],te) for tr,te in folds['Spatial blocks 10 km']]
rows=[]
for design,splits in folds.items():
 for seed in range(2026,2031):
  pred=np.empty(len(y))
  for tr,te in splits:
   m=RandomForestRegressor(n_estimators=300,min_samples_leaf=5,max_features=1.0,random_state=seed,n_jobs=2);m.fit(X[tr],y[tr]);pred[te]=m.predict(X[te])
  rows.append({'design':design,'forest_seed':seed,'r2':r2_score(y,pred),'rmse':np.sqrt(mean_squared_error(y,pred)),'mae':mean_absolute_error(y,pred)})
pd.DataFrame(rows).to_csv(R/'forest_seed_sensitivity.csv',index=False)
buf=d[(d.design=='Spatial blocks 10 km plus 1 km buffer')&(d.model=='Coordinate random forest')].copy();buf['biomass_band']=pd.cut(buf.observed,[0,200,400,np.inf],labels=['Below 200','200 to 400','Above 400'],right=False)
rows=[]
for band,z in buf.groupby('biomass_band',observed=True):rows.append({'biomass_band':str(band),'n':len(z),'rmse':np.sqrt(mean_squared_error(z.observed,z.predicted)),'mae':mean_absolute_error(z.observed,z.predicted),'bias':(z.predicted-z.observed).mean()})
pd.DataFrame(rows).to_csv(R/'buffered_forest_error_by_biomass.csv',index=False)
fig=plt.figure(figsize=(8,6.5)); gs=fig.add_gridspec(2,2); axs=[fig.add_subplot(gs[0,0]),fig.add_subplot(gs[0,1]),fig.add_subplot(gs[1,:])];res=buf.predicted-buf.observed;lo=0;hi=max(buf.observed.max(),buf.predicted.max())*1.04
axs[0].scatter(buf.observed,buf.predicted,s=14,c='#236f70',alpha=.7);axs[0].plot([lo,hi],[lo,hi],c='#777777',ls='--');axs[0].set(xlabel='Observed AGB (Mg/ha)',ylabel='Predicted AGB (Mg/ha)',title='Buffered forest predictions',xlim=(lo,hi),ylim=(lo,hi))
axs[1].hist(res,bins=15,color='#236f70',edgecolor='white');axs[1].axvline(0,c='black',ls='--',lw=.8);axs[1].set(xlabel='Prediction minus observation (Mg/ha)',ylabel='Plot count',title='Residual distribution')
z=buf.merge(a[['plot','lon','lat']],on='plot');sc=axs[2].scatter(z.lon,z.lat,c=z.predicted-z.observed,cmap='RdBu_r',vmin=-max(abs(res)),vmax=max(abs(res)),s=18);axs[2].set(xlabel='Longitude',ylabel='Latitude',title='Spatial residuals');fig.colorbar(sc,ax=axs[2],label='Error (Mg/ha)');from matplotlib.ticker import MaxNLocator
axs[2].xaxis.set_major_locator(MaxNLocator(3));fig.tight_layout(h_pad=2);fig.savefig(R/'buffered_residual_diagnostics.png',dpi=220);plt.close(fig)
print(pd.read_csv(R/'forest_seed_sensitivity.csv').groupby('design')[['r2','rmse']].agg(['mean','std']).to_string());print(pd.DataFrame(rows).to_string(index=False))
