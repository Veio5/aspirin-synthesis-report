"""Assemble evidence only from this run and ask Solar for prose, never JSON."""
import csv,json,re,os,shutil,subprocess,math,hashlib,time
from pathlib import Path
R=Path('results')
MODEL='upstage/solar-pro4'
def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(name,data):
    (R/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
def check(condition,label):
    if not condition: raise ValueError(label)
def csv_rows(name):
    with (R/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def parts(s):
    labels={'O=S(=O)(O)O':'황산','O':'물','c1ccncc1':'피리딘','CC(=O)OC(C)=O':'무수물','CC(=O)Cl':'염화아세틸','CC(=O)O':'아세트산'}
    return ' · '.join(labels.get(x,x) for x in s if x) or '미지정'

def prepare(root,stats):
    rx=(R/'input.txt').read_text().strip()
    check(rx.endswith('>>'+stats['target']) and rx.count('>>')==1,'Wrong reaction')
    routes=load(R/'routes.json')
    alternatives=[]
    for n in routes[:3]:
        step=n['children'][0]
        alternatives.append([parts([step['children'][0]['smiles']]),round(float(step['metadata']['policy_probability']),4)])
    check([v[0] for v in alternatives]==['무수물','염화아세틸','아세트산'],'Check alternative order before plotting')
    a,scores=load(R/'ask.json')[0]
    p=csv_rows('parrot.csv')
    check(len(a)==len(scores)==5 and len(p)>=5 and p[0]['rxn_smiles']==rx,'Condition outputs mismatch')
    cond=[['모델 · 순위','제안 성분','온도 출력값¹','모델 점수']]
    for i in range(3):
        cond.append([f'ASKCOS  {i+1}',parts(a[i][1:4]),f'{float(a[i][0]):.2f}',f'{float(scores[i]):.5f}'])
    for i in (0,1,4):
        c=p[i]
        check(c['top-k']==f'top-{i+1}','Parrot order')
        cond.append([f'Parrot  {i+1}',parts([c[k] for k in ['catalyst1','solvent1','solvent2','reagent1','reagent2']]),'미예측',f"{float(c['scores']):.4f}"])
    check('황산' in cond[2][1] and '물' in cond[4][1] and cond[5][1]=='황산','Conditions changed; review interpretation')
    y=load(R/'yield.json')
    pred,sim,neighbor=y['prediction']
    check(len(neighbor)==5 and abs(pred-sum(neighbor)/5)<1e-6 and 0<=pred<=100 and y['mae']>y['baseline']>=0,'Check yield evaluation')
    mop=(R/'aspirin.out').read_text(errors='replace')
    check('JOB ENDED NORMALLY' in mop and 'FINAL HEAT OF FORMATION' in mop,'MOPAC failed')
    charge={int(i):(el,float(q)) for i,el,q in re.findall(r'^\s*(\d+)\s+([COH])\s+([-+]?\d+\.\d+)',mop.split('NET ATOMIC CHARGES')[-1].split('DIPOLE           ')[0],re.M)}
    charges=[['원자 번호','생성물의 위치','부분전하 (e)']]
    for i,el,title in [(11,'C','카복실 탄소'),(12,'C','에스터 카보닐 탄소'),(1,'O','에스터 가교 산소')]:
        check(charge[i][0]==el and abs(charge[i][1])<1,'Invalid charge')
        charges.append([el+str(i),title,f'{charge[i][1]:+.6f}'])
    tables=[[],[['탐색 반복','노드 수','재고 충족 경로','최고 상태 점수'],
       [str(stats['profiling']['iterations'])+'회',str(stats['number_of_nodes']),f"{stats['number_of_solved_routes']} / {stats['number_of_routes']}",f"{stats['top_score']:.5f}"]],cond,
       [['평가 항목','결과','근거'],['DRFP 회귀',f'{pred:.2f}%','이웃 5건 평균'],['시험 MAE',f"{y['mae']:.2f}%p",f"시험 {y['test']}건"],['중앙값 MAE',f"{y['baseline']:.2f}%p",f"학습 {y['train']}건"],['문헌 예측 [1]','89.3%','반응표면법'],['문헌 실험 [1]','88.7%','이온성 액체 촉매']],charges]
    save('tables.json',tables)
    save('sources.json',load(root/'inputs/sources.json'))
    ds=csv_rows('ds.csv')
    check([(int(x['oxygen']),float(x['probe_radius'])) for x in ds]==[(k,r) for k in (10,3) for r in (1.2,1.4,1.6)],'DS atom or probe mismatch')
    check(all(0<int(x['free'])<int(x['total'])==500 for x in ds),'DS counts')
    epi=load(R/'epi.json')
    check(len(epi)==5 and epi[2][2]=='135' and epi[2][3]=='' and epi[0][4]=='20.00','EPI data mismatch')
    audit=load(root/'inputs/historical-audit.json')
    save('audit.json',audit)
    save('comparison.json',load(root/'inputs/historical-comparison.json'))
    data={'반응':rx,'경로 후보 및 전개 확률':alternatives,'표':tables,'비교 기준':'문헌 [1] Ni et al. 이온성 액체 촉매, 87.8°C, 35.3분, 살리실산과 무수물 1:3. 황산 조건과 구분.',
          'EPI 실측 MP BP 압력':[x[1:5] for x in epi],
          '살리실산 Discovery Studio 거리 계산, 탐침 1.4 Å, 충돌 없는 방향 비율':{x['oxygen']:str(round(100*int(x['free'])/500,1))+'%' for x in [ds[1],ds[4]]},
          '이전 제출 당시 하네스 비교 (이번 실행과 별도)':{'OpenCode':audit['solar'],'Pi':audit['pi'],'OpenCode 검수':audit['review']}}
    (R/'evidence.txt').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
TOPICS=[
 ('아스피린의 합성 경로와 수율',['선정 이유','결합 변화','평가 범위']),
 ('합성 경로의 선택',['재고 기준','아세틸 공급원 비교','탐색의 한계']),
 ('황산과 물의 역할',['ASKCOS의 제안','Parrot의 제안','반응과 후처리']),
 ('수율 예측의 신뢰도',['전용 모델의 범위','DRFP 회귀와 기준선','문헌 수율의 해석']),
 ('아스피린의 전하 분포',['PM7 계산','카보닐 탄소의 비교','선택성 해석']),
 ('온도와 물질의 상태',['순물질의 상태','염화아세틸의 휘발','혼합물의 한계']),
 ('살리실산의 입체적 접근성',['충돌 검사','두 산소의 차이','정적 구조의 한계']),
 ('기존 하네스 비교와 결론',['비교 설계','수치 보존과 분량','합성 후보와 검증 과제'])]
def request(root,indices,attempt):
    topics={str(i+1):TOPICS[i][0]+' / '+' / '.join(TOPICS[i][1]) for i in indices}
    msg='집필 모드. 첨부된 SKILL.md의 집필 규칙과 evidence.txt의 실제 근거로 다음 번호만 작성하라. 한국어 논문체로 각 문단을 마침표로 끝내라. 각 번호에 본문 세 개를 순서대로 작성. 매 줄 형식은 번호|첫 문단|둘째 문단|셋째 문단. JSON과 마크다운은 쓰지 않는다. '+json.dumps(topics,ensure_ascii=False)
    skill=root/'skill/synthesis-report/SKILL.md'
    cmd=[shutil.which('opencode'),'run','-m',MODEL,'--format','json',msg,'-f',str(skill),'-f',str(skill.with_name('writing.md')),'-f',str((R/'evidence.txt').resolve())]
    env=dict(os.environ,OPENCODE_CONFIG_CONTENT=json.dumps({'permission':{'*':'deny'}}))
    proc=subprocess.run(cmd,capture_output=True,encoding='utf8',errors='replace',env=env,timeout=300)
    events=[json.loads(l) for l in proc.stdout.splitlines() if l.startswith('{')]
    raw='\n'.join(e['part']['text'] for e in events if e['type']=='text')
    Path(f'logs/writer-{attempt}.txt').write_text(raw,encoding='utf8')
    print('Solar',attempt,'characters',len(raw),flush=True)
    if any(e.get('error',{}).get('data',{}).get('statusCode') in (401,403) for e in events):
        raise RuntimeError('Check Upstage authentication in OpenCode')
    return raw, [e['timestamp'] for e in events if e['type']=='text']

def compose(root):
    found={}
    stamps=[]
    evidence=(R/'evidence.txt').read_text(encoding='utf8')
    for attempt in range(1,6):
        todo=[i for i in range(8) if i not in found]
        if not todo:break
        raw,times=request(root,todo,attempt)
        stamps.extend(times)
        for line in re.sub(r'\r?\n[ \t]*\|','|',raw).splitlines():
            cols=[x.strip() for x in line.strip().strip('|').split('|')]
            if len(cols)==2 and cols[0].isdigit():
                sentences=re.split(r'(?<=\.)\s+',cols[1])
                if len(sentences)>=3:
                    cols=[cols[0],sentences[0],sentences[1],' '.join(sentences[2:])]
            if len(cols)!=4 or not cols[0].isdigit():continue
            i=int(cols[0])-1
            if i not in todo:continue
            if i==2 and re.search(r'\d\s*(°|℃|K\b)',line):continue
            if i==3 and ('정확도' in line or 'DRFP' not in line):continue
            if i==6 and ('O10' not in line or 'O3' not in line):continue
            if i==7 and ('Pi' not in line or '황산' not in cols[3] or re.search(r'문단\s*수.{0,24}(다르|달랐|차이)|마지막에는|문단 수와',line)):continue
            if any(not x.endswith('.') for x in cols[1:]):continue
            if i==0 and '단순화' in line:continue
            if any(not 16<=len(x)<=190 or x not in raw for x in cols[1:]):continue
            if any(v not in evidence for v in re.findall(r'\d+\.\d+',line)):continue
            found[i]={'heading':TOPICS[i][0],'lead':'','sections':list(zip(TOPICS[i][1],cols[1:]))}
        print('Validated pages',sorted(i+1 for i in found),flush=True)
    check(len(found)==8,'Solar prose incomplete. Inspect logs/writer-*.txt')
    save('solar.json',dict(title=TOPICS[0][0],pages=[found[i] for i in range(5)]))
    save('bonus.json',dict(pages=[found[i] for i in range(5,8)]))
    save('author.json',dict(model=MODEL,timestamps=stamps,raw_files='logs/writer-*.txt',skill_sha256=hashlib.sha256((root/'skill/synthesis-report/SKILL.md').read_bytes()).hexdigest()))





