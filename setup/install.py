"""Per-user Windows installer, invoked with managed Python 3.12."""
import concurrent.futures, getpass, hashlib, json, os, shutil, subprocess, sys, tarfile, time, zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
ROOT=HERE.parent
BASE=Path(os.environ['ASPIRIN_HOME'])
CACHE=BASE/'downloads'
MODELS=BASE/'models'
UV=BASE/'uv.exe'
ASSETS=json.loads((HERE/'assets.json').read_text())
MEMBERS=json.loads((HERE/'members.json').read_text())
OPENCODE=BASE/'bin/opencode.exe'
MOPAC=BASE/'mopac/bin/mopac.exe'

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def valid(p,meta):
    if not p.is_file() or not p.stat().st_size: return False
    if meta['sha256']: return digest(p)==meta['sha256']
    return False

def fetch(name):
    meta=ASSETS[name]
    path=CACHE/name
    if valid(path,meta): return path
    partial=path.with_suffix(path.suffix+'.partial')
    print('[download]',name,flush=True)
    if name=='zinc_stock.hdf5':
        from stock import download
        download(partial,meta['url'])
        if valid(partial,meta):
            partial.replace(path)
            return path
        partial.unlink(missing_ok=True)
        raise RuntimeError('ZINC hash mismatch, retry installation')
    for attempt in range(5):
        cmd=['curl.exe','-fsSL','--proto','=https','--proto-redir','=https','--connect-timeout','40','--speed-limit','500','--speed-time','120','--max-time','3600']
        if 'byte_range' in meta:
            cmd+=['--max-filesize','8192','-r',meta['byte_range']]
        elif partial.exists() and partial.stat().st_size:
            cmd+=['-C','-']
        result=subprocess.run(cmd+['-o',str(partial),meta['url']])
        if valid(partial,meta):
            partial.replace(path)
            return path
        if result.returncode in (0,33,36,416):
            partial.unlink(missing_ok=True)
        time.sleep(2+attempt*2)
    raise RuntimeError(f'Download or SHA-256 check failed for {name}. Check connection and retry.')

def put(stream,target):
    target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_suffix(target.suffix+'.tmp')
    with temp.open('wb') as out:
        shutil.copyfileobj(stream,out)
    # The interactive OpenCode launcher may already be running on Windows.
    if target == OPENCODE and target.is_file() and digest(temp) == digest(target):
        temp.unlink()
        return
    temp.replace(target)

def unzip(name,folder,prefix='',strip=True):
    with zipfile.ZipFile(CACHE/name) as archive:
        for item in archive.infolist():
            if item.is_dir():continue
            rel=item.filename.partition('/')[2] if strip else item.filename
            if not rel.startswith(prefix) or not rel:continue
            dest=(folder/rel).resolve()
            if not dest.is_relative_to(folder.resolve()):raise ValueError(rel)
            with archive.open(item) as f:put(f,dest)

def install_assets():
    CACHE.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch,ASSETS))
    print('[setup] Extracting verified models')
    az=MODELS/'aizynthfinder'
    dr=MODELS/'drfp'
    parrot=MODELS/'Parrot'
    ask=MODELS/'context_recommender'
    unzip('az.zip',az,'aizynthfinder/')
    unzip('drfp.zip',dr,'src/drfp/')
    unzip('drfp.zip',dr,'data/uspto_yields_')
    unzip('ask.zip',ask,'app/')
    unzip('parrot.zip',parrot)
    unzip('mopac.zip',BASE/'mopac')
    with tarfile.open(CACHE/'opencode.tgz') as t:
        put(t.extractfile('package/bin/opencode.exe'),OPENCODE)
    with tarfile.open(CACHE/'ask.tar.gz') as t:
        context=ask/'app/resources/models/context/v1'
        for item in t:
            if item.isfile() and Path(item.name).name in MEMBERS and 'v1' in Path(item.name).parts:
                put(t.extractfile(item),context/Path(item.name).name)
    unzip('parrot-model.zip',parrot/'outputs',strip=False)
    mapping='USPTO_condition_alldata_idx.pkl'
    label=parrot/'dataset/source_dataset/USPTO_condition_final'/mapping
    import struct, zlib, io
    # Only the small label map from the authors' 535 MB ZIP is needed at inference.
    chunk=(CACHE/'parrot-index.bin').read_bytes()
    offset=30+sum(struct.unpack_from('<HH',chunk,26))
    put(io.BytesIO(zlib.decompress(chunk[offset:],-15)),label)
    for file,expected in MEMBERS.items():
        if digest(label if file==mapping else context/file)!=expected:
            raise RuntimeError('Model file integrity check failed: '+file)
    p=parrot/'inference.py'
    # Windows single-row inference. Avoid pandarallel on spawn.
    p.write_text(p.read_text(encoding='utf8').replace('test_df.text.parallel_apply(', 'test_df.text.apply('),encoding='utf8')
    data=az/'data'
    data.mkdir(exist_ok=True)
    for name in ['uspto_model.onnx','uspto_templates.csv.gz','uspto_filter_model.onnx','zinc_stock.hdf5']:
        if not (data/name).exists() or not valid(data/name,ASSETS[name]):
            shutil.copyfile(CACHE/name,data/name)
    p=data.as_posix()
    (data/'config.yml').write_text(json.dumps({'expansion':{'uspto':[p+'/uspto_model.onnx',p+'/uspto_templates.csv.gz']},'filter':{'uspto':p+'/uspto_filter_model.onnx'},'stock':{'zinc':p+'/zinc_stock.hdf5'}}),encoding='utf8')

def py(name):return MODELS/name/'.venv/Scripts/python.exe'

def requirements(req):
    from stock import download
    pins=json.loads((HERE/'wheels.json').read_text())
    folder=BASE/'wheels'
    folder.mkdir(exist_ok=True)
    lines=[]
    for line in (HERE/(req+'.txt')).read_text(encoding='utf-8-sig').splitlines():
        meta=pins.get(line.strip())
        if not meta:
            lines.append(line)
            continue
        wheel=folder/meta['url'].split('/')[-1]
        if not valid(wheel,meta):
            tmp=wheel.with_suffix('.partial')
            for attempt in range(2):
                download(tmp,meta['url'],meta['size'],line,4*1024*1024)
                if valid(tmp,meta):
                    tmp.replace(wheel)
                    break
                tmp.unlink()
            else:raise RuntimeError('Wheel integrity failure: '+line)
        lines.append(wheel.as_uri())
    spec=folder/(req+'.txt')
    spec.write_text(chr(10).join(lines)+chr(10),encoding='utf8')
    return spec

def packages():
    for name,req,v in [('main','main','3.12.11'),('drfp','drfp','3.12.11'),('aizynthfinder','az','3.12.11'),('context_recommender','context_recommender','3.8.20'),('Parrot','Parrot','3.8.20')]:
        print('[environment]',name,flush=True)
        if not py(name).exists():
            subprocess.run([UV,'venv','--managed-python','--python',v,py(name).parents[1]],check=True)
        spec=requirements(req)
        for trial in range(3):
            rc=subprocess.call([UV,'pip','install','-q','--no-deps','--python',py(name),'-r',spec])
            if not rc:break
        else:raise RuntimeError('Dependency install failed: '+name)
        if name in ('drfp','aizynthfinder'):
            site=py(name).parents[1]/'Lib/site-packages'
            # Relative .pth files are portable across non-English account names.
            (site/'synthesis.pth').write_text('../../..'+('/src' if name=='drfp' else '')+'\n',encoding='ascii')

def smoke():
    checks={'main':'import docx','drfp':'from drfp import DrfpEncoder','aizynthfinder':'from aizynthfinder.aizynthfinder import AiZynthFinder;import matplotlib','context_recommender':'from app.v1.services.predictor import NeuralNetContextRecommender','Parrot':'import inference'}
    for name,code in checks.items():
        print('[check]',name,flush=True)
        subprocess.run([py(name),'-c',code],cwd=MODELS/name,check=True)
    subprocess.run([OPENCODE,'--version'],check=True)

def main():
    action=sys.argv[1]
    os.environ.update(SYNTH_MODELS=str(MODELS),MOPAC_EXE=str(MOPAC),PATH=str(BASE/'bin')+os.pathsep+os.environ['PATH'],ASPIRIN_PORTABLE='1')
    marker=BASE/'ready.txt'
    version=hashlib.sha256(''.join(digest(p) for p in sorted(HERE.glob('*')) if p.is_file()).encode()).hexdigest()
    required=[OPENCODE,MOPAC,*(py(m) for m in ['main','drfp','aizynthfinder','Parrot','context_recommender']),
              MODELS/'aizynthfinder/data/zinc_stock.hdf5',MODELS/'aizynthfinder/data/config.yml',
              MODELS/'Parrot/outputs/Parrot_train_in_USPTO_Condition_enhance/pytorch_model.bin',
              MODELS/'context_recommender/app/resources/models/context/v1/weights.h5',
              MODELS/'drfp/data/uspto_yields_above.csv']
    if action=='install' or not marker.exists() or marker.read_text()!=version or not all(x.is_file() for x in required):
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            jobs=[pool.submit(task) for task in (packages,install_assets)]
            for job in jobs:job.result()
        smoke()
        marker.write_text(version)
    print('Environment ready:',BASE)
    if action=='install':return
    if action!='install' and not os.getenv('UPSTAGE_API_KEY'):
        auth=Path(os.getenv('XDG_DATA_HOME',Path.home()/'.local/share'))/'opencode/auth.json'
        if not auth.is_file() or 'upstage' not in json.loads(auth.read_text(encoding='utf8')):
            if not sys.stdin.isatty():raise SystemExit('Run START.cmd once in a console, or configure UPSTAGE_API_KEY.')
            key=getpass.getpass('Upstage API key (hidden, this session only): ').strip()
            if not key:raise SystemExit('Solar Pro 4 needs an Upstage API key. https://console.upstage.ai/')
            os.environ['UPSTAGE_API_KEY']=key
    if action=='chat':
        os.environ['PATH']=str(py('main').parent)+os.pathsep+os.environ['PATH']
        sys.exit(subprocess.call([OPENCODE,'-m','upstage/solar-pro4'],cwd=ROOT))
    subprocess.run([py('main'),'-u',ROOT/'run.py',sys.argv[2]],cwd=ROOT,check=True)

if __name__=='__main__':main()
