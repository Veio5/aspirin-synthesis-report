from rdkit import Chem
from rdkit.Chem import AllChem
from pathlib import Path
import json
import sys
if '--geometry-only' not in sys.argv:
    b=Path('C:/EPISUITE41/EXP_MBVP.DB').read_bytes()
    rows=[]
    for cas in ['000069-72-7','000108-24-7','000050-78-2','000064-19-7','000075-36-5']:
     i=b.index(cas.encode()+b'\0')
     rows.append([v.decode('ascii') for v in b[i:i+300].split(b'\0')[:9]])
    Path('results/epi.json').write_text(json.dumps(rows,indent=2))
mol=Chem.AddHs(Chem.MolFromSmiles('O=C(O)c1ccccc1O'))
ids=AllChem.EmbedMultipleConfs(mol,numConfs=30,randomSeed=2026)
opt=AllChem.MMFFOptimizeMoleculeConfs(mol,maxIters=500)
e,i=min((e,i) for i,(s,e) in enumerate(opt) if not s)
Chem.MolToMolFile(mol,'results/salicyl.mol',confId=i)
with open('results/coords.txt','w') as f:
 for atom,xyz in zip(mol.GetAtoms(),mol.GetConformer(i).GetPositions()):
  print(atom.GetSymbol(),*xyz,file=f)
print(e)
