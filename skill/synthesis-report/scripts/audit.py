from review import *
out={}
for k in ['solar','pi','review']:
 d=json.loads(P('results/'+k+'.json').read_text(encoding='utf8'))
 parts=[v for x in d['pages'] for h,v in x['sections']]
 refs=['75.98','14.02','11.80','88.7','0.679740','0.670810']
 out[k]=dict(paragraphs=len(parts),chars=sum(map(len,parts)),length_ok=sum(100<=len(s)<=150 for s in parts),body=[n for n in refs if n in ' '.join(parts)],all_text=[n for n in refs if n in str(d)])
save('audit',out)
print(out)
