import subprocess,json,re,pathlib,shutil,sys
p=pathlib.Path
model='upstage/solar-pro4'
cmd=[shutil.which('opencode'),'run','-m',model,'--format','json','첨부된 SKILL.md를 읽고 evidence.txt만 근거로 집필 규칙의 JSON만 출력해. 도구 사용 금지.','-f','skill/synthesis-report/legacy-writing.md','-f','results/evidence.txt']
r=subprocess.run(cmd,capture_output=True,encoding='utf8')
events=[json.loads(l) for l in r.stdout.splitlines() if l.startswith('{')]
raw=''.join(e['part']['text'] for e in events if e['type']=='text')
if not raw:sys.exit('Check OpenCode Upstage authentication')
s=re.sub(r',\s*([}\]])',r'\1',raw[raw.index('{'):raw.rindex('}')+1])
a=json.loads(s)
assert len(a['pages'])==5 and all(len(x['sections'])==3 for x in a['pages'])
p('results/solar.json').write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf8')
p('results/author.json').write_text(json.dumps(dict(model=model,timestamps=[e['timestamp'] for e in events],raw=raw),ensure_ascii=False),encoding='utf8')

