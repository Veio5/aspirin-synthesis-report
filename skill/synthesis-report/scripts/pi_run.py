from review import *
import sys,http.server,threading,os,tempfile,time
prompt='첨부된 SKILL.md를 읽고 evidence.txt만 근거로 집필 규칙의 JSON만 출력해. 도구 사용 금지.'
class Local(http.server.BaseHTTPRequestHandler):
 def do_POST(self):
  body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  text=json.dumps(body['messages'],ensure_ascii=False)
  if not all(s in text for s in (prompt,'MOPAC','아스피린','75.98','synthesis-report')):return self.send_error(400)
  sysmsg=next((m['content'] for m in body['messages'] if m['role']=='system'),'')
  sysmsg=str(sysmsg).split('Current date')[0].split('Current working')[0][:700]
  raw=invoke('Pi system instruction: '+sysmsg+'\n'+prompt,[skill,ev])
  save('pi_raw',dict(model=model,system=sysmsg,raw=raw))
  self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers()
  for delta,stop in [({'role':'assistant','content':raw},None),({},'stop')]:
   v=dict(id='report',object='chat.completion.chunk',created=int(time.time()),model='solar-pro4',choices=[dict(index=0,delta=delta,finish_reason=stop)])
   self.wfile.write(('data: '+json.dumps(v)+'\n\n').encode())
  self.wfile.write(b'data: [DONE]\n\n')
with tempfile.TemporaryDirectory() as tmp,http.server.HTTPServer(('127.0.0.1',0),Local) as h:
 cfg=dict(baseUrl='http://127.0.0.1:%d/v1'%h.server_port,api='openai-completions',apiKey='local',models=[dict(id='solar-pro4',contextWindow=64000,maxTokens=8000)])
 P(tmp,'models.json').write_text(json.dumps(dict(providers=dict(bridge=cfg))))
 threading.Thread(target=h.serve_forever,daemon=True).start()
 cli=P(sys.argv[1]).resolve()
 r=subprocess.run(['node',str(cli),'-p','--model','bridge/solar-pro4','-nt','-ne','-nc','-ns','-np','--no-session','@'+str(skill.resolve()),'@'+str(ev.resolve()),prompt],env=dict(os.environ,PI_CODING_AGENT_DIR=tmp),encoding='utf8',capture_output=True,timeout=125)
 h.shutdown()
 print(r.returncode,r.stderr[-300:],len(r.stdout))
 b=parse(r.stdout);save('pi',b)

