from rdkit import Chem
from rdkit.Chem import Draw,rdChemReactions
from pathlib import Path
import json
rx=Path('results/input.txt').read_text().strip().splitlines()[-1]
if rx.endswith('>>CC(=O)Oc1ccccc1C(=O)O'):rx+='.CC(=O)O'
im=Draw.ReactionToImage(rdChemReactions.ReactionFromSmarts(rx,useSmiles=True),subImgSize=(370,300))
im.save('report/route.png')
rs=json.loads(Path('results/routes.json').read_text())[:3]
ms=[Chem.MolFromSmiles(r['children'][0]['children'][0]['smiles']) for r in rs]
Draw.MolsToGridImage(ms,molsPerRow=3,subImgSize=(420,220),legends=[chr(65+i)+'   '+format(r['children'][0]['metadata'].get('policy_probability',0),'.4f') for i,r in enumerate(rs)]).save('report/options.png')

