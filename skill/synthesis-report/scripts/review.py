import json,subprocess,shutil,re,hashlib,pathlib
P=pathlib.Path
skill=P('skill/synthesis-report/legacy-writing.md');ev=P('results/evidence.txt')
model='upstage/solar-pro4'
def invoke(msg,files):
 cmd=[shutil.which('opencode'),'run','-m',model,'--format','json',msg]
 for f in files:cmd+=['-f',str(f)]
 r=subprocess.run(cmd,capture_output=True,encoding='utf8',check=True)
 records=[json.loads(l) for l in r.stdout.splitlines() if l.startswith('{')]
 raw=''.join(e['part']['text'] for e in records if e['type']=='text')
 if not raw:raise ValueError([(e.get('type'),e.get('error',{}).get('data',{}).get('message','')[:100]) for e in records][-4:])
 return raw
def parse(raw):
 return json.loads(re.sub(r',\s*([}\]])',r'\1',raw[raw.index('{'):raw.rindex('}')+1]))
def save(name,a):P('results/'+name+'.json').write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
 a=json.loads(P('results/solar.json').read_text(encoding='utf8'))
 msg='동일한 SKILL.md와 evidence.txt로 작성된 solar.json을 검수하고 전체 보고서를 다시 작성한다. 수치와 단위, 재고와 실험의 차이, 수율의 한계, 물의 역할을 검토한다. 본문에서 집필 지시와 쪽 번호 설명은 빼고 한국어 문장으로 쓴다. 원래 5쪽 JSON 형식만 반환. 도구 사용 금지.'
 raw=invoke(msg,[skill,ev,'results/solar.json'])
 save('review_raw',{'model':model,'prompt':msg,'raw':raw})
 b=parse(raw);save('review',b)
 def metrics(d):
  parts=[v for x in d['pages'] for h,v in x['sections']]
  t=' '.join(parts)
  return [len(parts),sum(map(len,parts)),sum(100<=len(s)<=150 for s in parts),sum(n in t for n in ['75.98','14.02','11.80','88.7','0.679740','0.670810'])]
 result=dict(skill=hashlib.sha256(skill.read_bytes()).hexdigest(),evidence=hashlib.sha256(ev.read_bytes()).hexdigest(),single=metrics(a),review=metrics(b))
 save('comparison',result);print(result)


