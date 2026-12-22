from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
P=Path(__file__).resolve().parent
fig,ax=plt.subplots(figsize=(10,5));ax.set(xlim=(0,10),ylim=(0,5));ax.axis('off')
nodes={'source':(1.6,3.9,'Versioned public archive\n3 source spreadsheets'),'audit':(5,3.9,'Record and unit audit\nComponent reconciliation'),'field':(8.3,3.9,'140 field plots\nCoordinate controls'),'history':(5,1.2,'64 historical locations\nPaired change and bootstrap'),'validation':(8.3,1.2,'Random, blocked, buffered CV\nErrors and seed sensitivity'),'output':(1.6,1.2,'Traceable outputs\nTables, figures, code')}
for key,(x,y,txt) in nodes.items():
 ax.add_patch(FancyBboxPatch((x-1.45,y-.48),2.9,.96,boxstyle='round,pad=.06',facecolor='#edf4f2',edgecolor='#286762',linewidth=1.2));ax.text(x,y,txt,ha='center',va='center',fontsize=10)
def arrow(start,end):ax.annotate('',xy=end,xytext=start,arrowprops={'arrowstyle':'->','color':'#3c5555','lw':1.5})
arrow((3.1,3.9),(3.5,3.9));arrow((6.5,3.9),(6.8,3.9));arrow((5,3.35),(5,1.75));arrow((8.3,3.35),(8.3,1.75));arrow((3.5,1.2),(3.1,1.2));ax.plot([8.3,8.3,1.6],[.7,.4,.4],color='#3c5555',lw=1.5);arrow((1.6,.4),(1.6,.7));ax.text(5,.1,'Historical records remain separate from the field-plot predictive response.',ha='center',fontsize=9,color='#333333')
fig.tight_layout();fig.savefig(P/'results/Supplementary_Figure_S1_Workflow.png',dpi=220);plt.close(fig)
