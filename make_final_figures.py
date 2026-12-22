from pathlib import Path
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;R=P/'results'
A=pd.read_csv(R/'audited_140_plots.csv',float_precision='round_trip');HP=pd.read_csv(R/'historical_64_plots.csv',float_precision='round_trip');M=pd.read_csv(R/'coordinate_control_metrics.csv')
fig,axs=plt.subplots(1,2,figsize=(10,4))
for ax,df,field,title in [(axs[0],A,'tree_agb_Mg_ha','140 field plots'),(axs[1],HP,'agb_2023','64 historical locations')]:
 s=ax.scatter(df.lon,df.lat,c=df[field],cmap='viridis',s=24);ax.set(xlabel='Longitude (degrees)',ylabel='Latitude (degrees)',title=title);fig.colorbar(s,ax=ax,label='Reported AGB (Mg/ha)')

from matplotlib.ticker import MaxNLocator
for ax in axs:ax.xaxis.set_major_locator(MaxNLocator(4))
fig.tight_layout();fig.savefig(R/'plot_coverage.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4));designs=M.design.unique();pos=np.arange(len(designs));labels=['Random','5 km blocks','10 km blocks','10 km + buffer'];colors=['#7c8c94','#a86c40','#50918b','#193e48']
for i,(model,color) in enumerate(zip(M.model.unique(),colors)):
 vals=M[M.model==model];ax.bar(pos+(i-1.5)*.19,vals.rmse_Mg_ha,width=.19,label=model,color=color)
ax.set(xticks=pos,xticklabels=labels,ylabel='Pooled out-of-fold RMSE (Mg/ha)',title='Coordinate-only predictive controls');ax.legend(fontsize=8,ncol=2);fig.tight_layout();fig.savefig(R/'validation_comparison.png',dpi=180);plt.close(fig)
