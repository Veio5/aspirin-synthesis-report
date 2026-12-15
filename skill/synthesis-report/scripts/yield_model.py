import csv,sys,pathlib,json,numpy as np
from rdkit import Chem as C, RDLogger
from drfp import DrfpEncoder
RDLogger.DisableLog('rdApp.*')
out=pathlib.Path('results')
rx=(out/'input.txt').read_text().strip()
def fp(x):return np.asarray(DrfpEncoder.encode(x)[0],dtype=bool)
t=fp(rx);np.save(out/'drfp.npy',t)
def pairs(s):
 l,r=s.split('>>')
 if 'CC(=O)OC(C)=O' not in l.split('.'):return False
 a,b=map(C.MolFromSmiles,(l,r))
 if not a or not b:return False
 oh=C.MolFromSmarts('c[OH]');ac=C.MolFromSmarts('cOC(=O)C')
 return len(a.GetSubstructMatches(oh))>len(b.GetSubstructMatches(oh)) and len(a.GetSubstructMatches(ac))<len(b.GetSubstructMatches(ac))
if not pairs(rx):sys.exit('Outside O-acetylation scope')
rows={}
for file in sorted(pathlib.Path(sys.argv[1]).glob('uspto_yields_*.csv')):
 for d in csv.DictReader(file.open()):
  s=d['rxn']
  if 'CC(=O)OC(C)=O' not in s or not pairs(s):continue
  p=s.split('>>')[1]
  if rx.split('>>')[1] in p.split('.') or not 0<float(d['yield'])<=100:continue
  rows.setdefault(p,d)
print(len(rows),flush=True)
data=list(rows.values())
X=np.array([fp(d['rxn']) for d in data]);y=np.array([float(d['yield']) for d in data])
train=np.array([i for i,d in enumerate(data) if d['split']=='train'],int)
test=np.array([i for i,d in enumerate(data) if d['split']=='test'],int)
print(len(train),len(test),flush=True)
if len(train)<10 or len(test)<5:sys.exit('Too few examples')
def predict(x):
 sim=(X[train]&x).sum(1)/(X[train]|x).sum(1)
 idx=np.argsort(-sim,kind='stable')[:5]
 return y[train[idx]].mean(),sim[idx].tolist(),y[train[idx]].tolist()
pred=[predict(X[i])[0] for i in test]
json.dump(dict(train=len(train),test=len(test),prediction=predict(t),mae=np.abs(y[test]-pred).mean(),baseline=np.abs(y[test]-np.median(y[train])).mean()),open(out/'yield.json','w'))
