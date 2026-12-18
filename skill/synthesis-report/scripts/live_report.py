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
          '살리실산 거리 계산, 탐침 1.4 Å, 충돌 없는 방향 비율':{x['oxygen']:str(round(100*int(x['free'])/500,1))+'%' for x in [ds[1],ds[4]]},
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

def briefs():
    data=load(R/'evidence.txt')
    t=data['표']
    methods=load(R/'methods.json')
    geometry='Discovery Studio' if methods['distance']=='BIOVIA' else 'Python math.dist'
    props='EPI Suite 내장 실측 자료' if methods['epi']=='installed' else '기존 EPI Suite 실측 자료의 저장값'
    record=load(R/'audit.json')
    return [
      ['대상 아스피린. 선정 기준은 살리실산의 두 작용기 중 한 곳의 변화 추적 가능성',
       '살리실산 + 아세트산 무수물 → 아스피린 + 아세트산. 페놀성 산소 아세틸화, 에스터 형성, 카복실기 유지',
       '범위는 모델에 의한 합성 경로, 반응 조건, 수율 검토. 실제 합성 실험 없음'],
      ['AiZynthFinder ZINC 재고 등재 경로 수 / 전체 경로 수 = '+t[1][1][2]+'. 등재와 실제 구매 가능성은 별개',
       '아세틸 공급원별 전개 확률 '+str(data['경로 후보 및 전개 확률'])+'. 살리실산과 아세트산 무수물 1단계 경로 우선',
       '전개 확률은 실험 성공률과 다름. SynthEx 미실행'],
      ['ASKCOS v1. '+', '.join(str(j)+'위 '+t[2][j][1] for j in range(1,4))+'. 온도 단위 미확인. 순위와 성분을 이 순서 그대로 기재',
       'Parrot 첫째 후보 '+t[2][4][1].replace(' · ','과 ')+', 둘째 후보 '+t[2][5][1]+'. 온도 미예측',
       '두 모델 공통 황산. 물은 아세트산 무수물을 가수분해할 수 있어 황산만 명시된 후보 우선 검토. 물의 후처리 용도는 가설'],
      ['Yield-BERT의 Buchwald–Hartwig 및 Suzuki 전용 모델 적용 범위 밖인 페놀 아세틸화. 범용 모델은 검증 보류',
       'DRFP 지문과 최근접 이웃 5건의 평균으로 탐색적 수율 산출. '+str(t[3][1:4])+'. 시험 오차가 중앙값 기준선보다 커 참고용',
       data['비교 기준']+str(t[3][4:])],
      ['아스피린 생성물에 대한 MOPAC PM7 구조 최적화와 부분전하 계산. '+str(t[4][-1]),
       '생성물의 두 카보닐 탄소 부분전하 비교 '+str(t[4][1:3]),
       '생성물의 전하만으로 전이 상태와 반응 속도, 선택성, 수율 판단 불가'],
      [props+'. 상압 25°C와 문헌 비교 온도 87.8°C 모두 순물질 살리실산과 아스피린은 고체, 아세트산 무수물은 액체. 아스피린 끓는점 미수록',
       '대안 염화아세틸의 상압 끓는점 '+data['EPI 실측 MP BP 압력'][-1][2]+'°C. 문헌 비교 온도에서는 휘발 손실 우려',
       '반응액 용해도 미측정. 순물질 상태로 석출 확정 불가. 문헌 온도는 황산 조건이 아님'],
      ['살리실산 RDKit MMFF 최저 에너지 구조 한 개. '+geometry+' 원자 간 거리로 산소마다 탐침 500방향 충돌 검사',
       '반경 1.4 Å 탐침의 충돌 없는 비율. 페놀 O10 및 카복실 OH의 O3 순서 '+str(data['살리실산 거리 계산, 탐침 1.4 Å, 충돌 없는 방향 비율']),
       '단일 정적 구조의 접근성과 실제 반응성은 별개. 생성물의 MOPAC 전하와도 구분'],
      ['과거 동일 스킬 비교. OpenCode와 Pi 각 1회. Pi가 OpenCode의 Solar 연결을 공유해 독립 비교에 한계',
       f"기존 OpenCode 본문 {record['solar']['chars']}자, Pi {record['pi']['chars']}자. Pi만 탐색 수율값 누락. OpenCode 검수 전후 여섯 수치 유지",
       '종합 결론. 살리실산과 아세트산 무수물의 단일 단계 경로 우선. 두 조건 모델 공통 황산 후보. 실제 분리 수율은 실험 검증 필요']]

def write_page(root,i,brief):
    import tempfile
    skill=root/'skill/synthesis-report/SKILL.md'
    h,labels=TOPICS[i]
    lines=[label+' — '+fact for label,fact in zip(labels,brief)]
    text=h+'\n'+'\n'.join(lines)
    folder=Path('logs')/str(i+1)
    folder.mkdir(exist_ok=True)
    evidence=folder/'evidence.txt'
    evidence.write_text(text,encoding='utf8')
    env=dict(os.environ,OPENCODE_CONFIG_CONTENT=json.dumps({'permission':{'*':'deny'}}))
    for attempt in range(1,6):
        msg='집필 모드. 첨부된 writing.md에 따라 evidence.txt의 세 항목을 순서대로 한 줄씩 총 세 줄의 한국어 본문으로 쓴다. 번호나 제목 없이 오직 본문 세 줄만 응답한다.'
        if i==2:msg+=' 첫 줄은 ASKCOS 순위, 두 번째 줄은 Parrot의 첫 후보 황산과 물 및 두 번째 후보 황산, 세 번째 줄은 가수분해 해석이다. 두 번째 줄에 Parrot과 황산과 물이라는 표현을 포함한다.'
        if i==3:msg+=' 첫 줄은 Yield-BERT, 두 번째 줄은 DRFP, 세 번째 줄은 문헌 조건만 다룬다.'
        if attempt>1:msg+=' 각 줄은 독립된 완전한 문장으로 끝내고 문단 사이에서만 줄을 바꾼다.'
        cmd=[shutil.which('opencode'),'run','-m',MODEL,'--format','json',msg]
        for f in [skill,skill.with_name('writing.md'),evidence.resolve()]:
            cmd+=['-f',str(f)]
        proc=subprocess.run(cmd,capture_output=True,encoding='utf8',errors='replace',env=env,timeout=240)
        events=[json.loads(l) for l in proc.stdout.splitlines() if l.startswith('{')]
        raw='\n'.join(e['part']['text'] for e in events if e['type']=='text')
        Path(f'logs/writer-{i+1}-{attempt}.txt').write_text(raw,encoding='utf8')
        if any(e.get('error',{}).get('data',{}).get('statusCode') in (401,403) for e in events):
            raise RuntimeError('Check Upstage authentication in OpenCode')
        parts=[re.sub(r'^\s*(?:[-*]|[123][.)])\s+','',s).strip() for s in raw.splitlines() if s.strip()]
        if len(parts)!=3 and len(parts)==1:
            parts=re.split(r'(?<=\.)\s+',parts[0])
        if len(parts)!=3 or any(not 15<=len(p)<=190 or not p.endswith('.') for p in parts):continue
        if any(n not in text for n in re.findall(r'\d+\.\d+',raw)):continue
        if re.search('지시문|작성해|집필|문단|소제목|서술한다|메틸 살리실산|단순화된다|중등|정확도|기재한다',raw):continue
        if i==2 and not re.search('미지정.*황산.*피리딘',parts[0]):continue
        if i==2 and ('ASKCOS' not in parts[0] or 'Parrot' not in raw or '황산' not in raw or '°' in raw or '황산과 물' in parts[0]):continue
        if i==2 and ('Parrot' not in parts[1] or '·대' in raw or '황산과 물' not in parts[1]):continue
        if i==3:
            if '정확도' in raw or 'DRFP' not in raw or '수율' not in raw:continue
            def subject(p):
                if '문헌' in p or '이온성' in p:return 2
                if 'DRFP' in p or 'MAE' in p:return 1
                return 0
            if sorted(map(subject,parts))==[0,1,2]:parts.sort(key=subject)
            elif 'DRFP' not in parts[1] or subject(parts[2])!=2:continue
        if i==6 and ('O10' not in raw or 'O3' not in raw):continue
        if i==7 and ('Pi' not in raw or '황산' not in parts[2]):continue
        print('Solar page',i+1,'OK attempt',attempt,flush=True)
        return {'heading':h,'lead':'','sections':list(zip(labels,parts))},[e['timestamp'] for e in events if e['type']=='text']
    raise ValueError(f'Solar page {i+1} failed validation; inspect logs')

def compose(root):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=2) as pool:
        outputs=list(pool.map(lambda pair:write_page(root,*pair),enumerate(briefs())))
    pages=[page for page,_ in outputs]
    save('solar.json',dict(title=TOPICS[0][0],pages=pages[:5]))
    save('bonus.json',dict(pages=pages[5:]))
    save('author.json',dict(model=MODEL,timestamps=[t for _,t in outputs],raw_files='logs/writer-*.txt',skill_sha256=hashlib.sha256((root/'skill/synthesis-report/SKILL.md').read_bytes()).hexdigest()))
