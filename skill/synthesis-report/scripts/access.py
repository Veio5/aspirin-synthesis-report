"""Open implementation of the same geometric test as access.pl, in angstrom."""
import math
from pathlib import Path
import csv

atoms=[]
for row in Path('results/coords.txt').read_text().splitlines():
    label,*coords=row.split()
    atoms.append((label,tuple(map(float,coords))))
radii={'O':1.52,'H':1.20,'C':1.70}
n=500
with Path('results/ds.csv').open('w',newline='') as stream:
    w=csv.writer(stream)
    w.writerow(['oxygen','carbonyl_O_distance','probe_radius','free','total'])
    for k in (9,2):
        symbol,center=atoms[k]
        if symbol!='O': raise ValueError('Unexpected atom ordering')
        for probe in (1.2,1.4,1.6):
            free=0
            for i in range(n):
                z=1-2*(i+.5)/n
                t=i*2.399963229728653
                d=1.52+probe
                h=d*math.sqrt(1-z*z)
                pos=(center[0]+h*math.cos(t),center[1]+h*math.sin(t),center[2]+d*z)
                if all(j==k or math.dist(pos,xyz)>=radii[s]+probe for j,(s,xyz) in enumerate(atoms)):
                    free+=1
            w.writerow([k+1,math.dist(center,atoms[0][1]),probe,free,n])
