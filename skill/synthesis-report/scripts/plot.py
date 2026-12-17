import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt,numpy as np
from rdkit import Chem
import csv
plt.rcParams['font.family']='Malgun Gothic'
m=Chem.MolFromMolFile('results/salicyl.mol',removeHs=False)
x=m.GetConformer().GetPositions()
fig,(ax,b)=plt.subplots(1,2,figsize=(10,3.25),gridspec_kw={'width_ratios':[1,1.15]})
navy='#15324A';teal='#00796E'
for bond in m.GetBonds():
 i,j=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
 ax.plot(*x[[i,j],:2].T,color='#708697',lw=4,zorder=0)
for i,atom in enumerate(m.GetAtoms()):
 z=atom.GetSymbol()
 ax.scatter(*x[i,:2],s={'C':330,'H':125,'O':440}[z]*(1+.16*x[i,2]),color={'C':navy,'O':'#CA493D','H':'#E1E8ED'}[z],edgecolor='white',zorder=3+x[i,2])
 if z=='O':ax.text(*x[i,:2],'O'+str(i+1),ha='center',va='center',fontsize=9,color='white',weight='bold',zorder=9)
ax.set_aspect('equal');ax.axis('off');ax.margins(.13)
a=np.loadtxt('results/ds.csv',delimiter=',',skiprows=1)
for j,col,name in [(0,teal,'페놀성 O10'),(1,navy,'카복실기 O3')]:
 bar=b.bar(np.arange(3)+.18*(2*j-1),a[j*3:j*3+3,3]/5,.34,color=col,label=name)
 b.bar_label(bar,fmt='%.1f%%',padding=3,fontsize=10)
b.set_xticks(range(3),['1.2 Å','1.4 Å','1.6 Å']);b.set_ylim(0,40);b.set_yticks([])
b.legend(ncol=2,loc='upper center',frameon=False);b.spines[:].set_visible(False);b.set_xlabel('탐침 반경',color=navy)
fig.tight_layout();fig.savefig('report/access.png',dpi=200)
