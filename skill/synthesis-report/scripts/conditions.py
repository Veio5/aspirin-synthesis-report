import sys,json,os,pathlib,subprocess
base=pathlib.Path(sys.argv[1]).resolve()
out=pathlib.Path('results').resolve()
route=json.loads((out/'routes.json').read_text())[0]
def walk(n):
 for r in n.get('children',[]):
  yield '.'.join(c['smiles'] for c in r['children'])+'>>'+n['smiles']
  for c in r['children']:yield from walk(c)
rx=list(walk(route))[::-1]
(out/'input.txt').write_text('\n'.join(rx)+'\n')
def run(d,*args):
 root=base/d
 return subprocess.check_call([str(root/'.venv/Scripts/python.exe'),*args],cwd=root)
if rx:
 code="import os,sys,json,pathlib;sys.path.insert(0,os.getcwd());from app.v1.services.predictor import NeuralNetContextRecommender as N;a=N().load();out=pathlib.Path(sys.argv[1]);json.dump([a.recommend(x,[],5,with_smiles=True) for x in (out/'input.txt').read_text().splitlines()],open(out/'ask.json','w'),default=str)"
 print(run('context_recommender','-c',code,str(out)),flush=True)
 print(run('Parrot','inference.py','--gpu','-1','--num_workers','1','--config_path','configs/config_inference_use_uspto.yaml','--input_path',str(out/'input.txt'),'--output_path',str(out/'parrot.csv')))


