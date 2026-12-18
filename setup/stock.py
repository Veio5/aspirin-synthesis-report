"""Resumable ranged download for the public {label} stock."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import time, subprocess, shutil

def download(temp,url,size=663232280,label='stock',block=16*1024*1024):
    start=temp.stat().st_size if temp.exists() else 0
    if start>size:
        raise RuntimeError(f'Unexpected stock download size')
    def part(a):
        b=min(size,a+block)-1
        target=Path(str(temp)+'.'+str(a))
        for attempt in range(4):
            if target.exists() and target.stat().st_size==b-a+1:return target
            subprocess.run(['curl.exe','-fsSL','--proto','=https','--proto-redir','=https',
                '--connect-timeout','45','--max-time','600','--max-filesize',str(b-a+1),
                '-r',f'{a}-{b}','-o',str(target),url])
            if target.exists() and target.stat().st_size==b-a+1:return target
            time.sleep(2**attempt)
        raise RuntimeError(f'{label} stock range {a}-{b} failed. Retry setup.')
    with ThreadPoolExecutor(4) as pool, temp.open('ab') as dest:
        for path in pool.map(part,range(start,size,block)):
            with path.open('rb') as src:shutil.copyfileobj(src,dest)
            dest.flush()
            path.unlink()
            print(f'[{label}]',dest.tell(),'/',size,flush=True)
