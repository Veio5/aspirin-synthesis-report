"""Run fresh predictions in a unique working directory. No fallback to submitted results."""
from pathlib import Path
import os, sys, subprocess, shutil, json, ast, datetime, hashlib, uuid, zipfile
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent
S = ROOT / 'skill/synthesis-report/scripts'
HOME = Path(os.getenv('SYNTH_MODELS', Path.home()/'organic-synthesis')).resolve()
TARGET = 'CC(=O)Oc1ccccc1C(=O)O'
def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def check_target(name):
    require(name.strip().lower() in {'아스피린','aspirin','acetylsalicylic acid',TARGET.lower()}, 'Only aspirin is validated in this workflow.')

def python_for(name):
    exe = HOME/name/'.venv/Scripts/python.exe'
    require(exe.is_file(),f'Missing model environment: {exe}')
    return exe

def write(file,data):
    Path(file).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

def run(name,*cmd,cwd=None):
    print('START',name,flush=True)
    with open(Path('logs')/(name+'.log'),'wb') as log:
        proc=subprocess.run(list(map(str,cmd)),cwd=cwd,stdout=log,stderr=subprocess.STDOUT,timeout=900)
    require(proc.returncode==0, f'{name} exited {proc.returncode}. See logs/{name}.log')
    print('OK',name,flush=True)

def validate_route():
    routes=json.loads(Path('results/routes.json').read_text())
    stats=ast.literal_eval(Path('results/stats.txt').read_text())
    require(stats['target']==TARGET and stats['is_solved'] and 3<=len(routes)<=stats['number_of_routes'] and 0<stats['number_of_solved_routes']<=stats['number_of_routes'],'Route unsolved or count mismatch')
    require(routes[0]['smiles']==TARGET,'Wrong product')
    nodes=routes[0]['children'][0]['children']
    require(all(n['in_stock'] and not n.get('children') for n in nodes),'First route not fully solved')
    require(sorted(n['smiles'] for n in nodes)==sorted(['CC(=O)OC(C)=O','O=C(O)c1ccccc1O']),'Unexpected first route; stop for review')
    return stats

def extras(az,mopac,perl):
    shutil.copyfile(ROOT/'inputs/aspirin.mop','results/aspirin.mop')
    run('mopac',mopac,'aspirin.mop',cwd='results')
    portable=os.getenv('ASPIRIN_PORTABLE')=='1'
    use_db=not portable and Path('C:/EPISUITE41/EXP_MBVP.DB').is_file()
    use_ds=not portable and perl.is_file()
    if not use_db:
        shutil.copyfile(ROOT/'inputs/epi-reference.json','results/epi.json')
    write('results/methods.json', {'epi':'installed' if use_db else 'reference','distance':'BIOVIA' if use_ds else 'Python'})
    run('epi_geometry',az,S/'prepare.py','--geometry-only' if not use_db else '--database')
    if use_ds:
        run('discovery',perl,S/'access.pl')
    else:
        run('distance_python',sys.executable,S/'access.py')
    run('plot',az,S/'plot.py')

def verify():
    import docx
    file=Path('report/report.docx')
    with zipfile.ZipFile(file) as z:
        require(z.testzip() is None,'Invalid DOCX')
    d=docx.Document(file)
    require(len(d.tables)==7 and len(d.inline_shapes)==3,'Missing tables or figures')
    paragraphs=[p.text for p in d.paragraphs]
    bodies=[v for k in ('solar','bonus') for page in json.loads(Path(f'results/{k}.json').read_text(encoding='utf8'))['pages'] for _,v in page['sections']]
    require(len(bodies)==24 and all(v in paragraphs for v in bodies),'Word body mismatch')
    require(all(any(v in x.read_text(encoding='utf8') for x in Path('logs').glob('writer-*.txt')) for v in bodies),'Unverified Solar prose')
    return {'tables':7,'images':3,'solar_paragraphs':len(bodies),'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}

def main():
    check_target(sys.argv[1] if len(sys.argv)>1 else '')
    import docx
    os.environ.update(PYTHONUTF8='1',LC_ALL='C')
    az=python_for('aizynthfinder')
    dr=python_for('drfp')
    for m in ['context_recommender','Parrot']:python_for(m)
    mopac=os.getenv('MOPAC_EXE') or shutil.which('mopac') or next((Path.home()/'AppData/Local/Programs').glob('MOPAC*/*/bin/mopac.exe'),None)
    perl=Path(os.getenv('DS_PERL','C:/Program Files/BIOVIA/Discovery Studio 2025/bin/perl.bat'))
    require(mopac and Path(mopac).is_file(),'Missing MOPAC_EXE')
    require(shutil.which('opencode'),'OpenCode not found')
    work=ROOT/'runs'/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S-')+uuid.uuid4().hex[:6])
    work.mkdir(parents=True)
    os.chdir(work)
    for folder in ('results','logs','report'): Path(folder).mkdir()
    print('RUN_DIRECTORY',work,flush=True)
    with ThreadPoolExecutor(2) as pool:
        extra=pool.submit(extras,az,mopac,perl)
        run('aizynthfinder',az,S/'route.py',HOME/'aizynthfinder/data/config.yml',TARGET)
        stats=validate_route()
        run('conditions',sys.executable,S/'conditions.py',HOME)
        run('yield',dr,S/'yield_model.py',HOME/'drfp/data')
        run('figures',az,S/'figures.py')
        extra.result()
    sys.path.insert(0,str(S))
    from live_report import prepare, compose
    prepare(ROOT,stats)
    compose(ROOT)
    run('word',sys.executable,S/'word.py')
    check=verify()
    check['raw_sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in Path('results').iterdir() if f.is_file()}
    write('verified.json',check)
    print('VERIFIED',work/'report/report.docx',flush=True)

if __name__=='__main__':
    main()
