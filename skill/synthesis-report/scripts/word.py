import json,pathlib
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
P=pathlib.Path
a=json.loads(P('results/solar.json').read_text(encoding='utf8'))
aspirin=P('results/input.txt').read_text().strip().endswith('>>CC(=O)Oc1ccccc1C(=O)O');d=Document();s=d.sections[0];s.page_width=Cm(21);s.page_height=Cm(29.7);s.left_margin=s.right_margin=Cm(2.2);s.top_margin=Cm(2.2);s.bottom_margin=Cm(2)
navy='15324A'; teal='006D69';gray='475E70'
def put(t,size=11,color=navy,b=False,p=None,after=6,before=0):
 if p is None:p=d.add_paragraph()
 f=p.paragraph_format;f.space_after=Pt(after);f.space_before=Pt(before);f.line_spacing=Pt(size*1.62)
 r=p.add_run(t);r.bold=b;r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string(color);r.font.name='Calibri';r._element.rPr.rFonts.set(qn('w:eastAsia'),'맑은 고딕')
 return p
put('ORGANIC SYNTHESIS      /      AI 신약 유기합성                                      '+a['title'],9,teal,True,s.header.paragraphs[0])
p=put('SOLAR PRO 4     •     OpenCode                                      AI 신약 유기합성 기말 프로젝트      /      ',9,gray,False,s.footer.paragraphs[0])
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
def table(rows):
 t=d.add_table(rows=0,cols=len(rows[0]))
 for i,row in enumerate(rows):
  for c,v in zip(t.add_row().cells,row):
   bg=OxmlElement('w:shd');bg.set(qn('w:fill'),navy if i==0 else ('E8F4F2' if i%2 else 'F3F6F9'));c._tc.get_or_add_tcPr().append(bg)
   put(str(v),9.5,'FFFFFF' if i==0 else navy,i==0,c.paragraphs[0],4,4)
for i,x in enumerate(a['pages']):
 if i:d.add_page_break()
 put('0%d     /     '%(i+1)+['TARGET','ROUTE SELECTION','CONDITIONS','YIELD','ELECTRONIC STRUCTURE'][i],11,teal,True)
 put(a['title'] if i==0 else __import__('re').sub(r'^\d+\s*쪽\s*','',x['heading']),20,navy,True,after=9)
 if x['lead']:put(x['lead'],12,teal,True,after=12)
 if i<2:
  d.add_picture('report/'+['route','options'][i]+'.png',width=Cm(16.4))
  put(['살리실산과 아세트산 무수물의 반응   |   생성물 아스피린과 부산물 아세트산','아세틸 공급원 후보   |   A 아세트산 무수물     B 염화아세틸     C 아세트산     ·     수치는 전개 확률'][i] if aspirin else ['RDKit reaction','Route alternatives'][i],9,gray,after=4)
 rows=json.loads(P('results/tables.json').read_text(encoding='utf-8-sig'))[i]
 if rows:table(rows)
 
 for h,v in x['sections']:
  put(h,12,teal,True,after=3,before=7);put(v,10.8,after=5)
 for ref in json.loads(P('results/sources.json').read_text(encoding='utf-8-sig'))[i]:put(ref,9,gray,before=6)
if P('results/bonus.json').exists():
 import csv
 ex=json.loads(P('results/bonus.json').read_text(encoding='utf8'))['pages']
 epi=json.loads(P('results/epi.json').read_text())
 audit=json.loads(P('results/audit.json').read_text())
 methods=json.loads(P('results/methods.json').read_text()) if P('results/methods.json').exists() else {'epi':'installed','distance':'BIOVIA'}
 epi_source='EPI Suite 4.11   /   EXP_MBVP.DB' if methods['epi']=='installed' else 'EPI Suite 4.11 기존 실측 자료   /   저장값 사용'
 dist_source='BIOVIA Discovery Studio 2025   /   MdmDiscoveryScript' if methods['distance']=='BIOVIA' else 'RDKit · Python math.dist   /   구면 탐침 거리 계산'
 ds=list(csv.DictReader(open('results/ds.csv')))
 for i,x in enumerate(ex):
  d.add_page_break()
  put('0%d     /     '%(6+i)+['PHYSICAL PROPERTIES','STERIC ACCESSIBILITY','HARNESS COMPARISON'][i],11,teal,True)
  put(x['heading'],18,navy,True,after=9)
  if x['lead']:put(x['lead'],11.5,teal,True,after=10)
  if i==0:
   rows=[['순물질','MP (°C)','BP (°C)','25°C','87.8°C']]
   for j,(name,line) in enumerate(zip(['살리실산','무수물¹','아스피린','아세트산','염화아세틸'],epi)):
    rows.append([name,line[2],(line[3] or '미수록')+('²' if j==0 else ''),['고체','액체','고체','액체','액체'][j],['고체','액체','고체','액체','기체'][j]])
   table(rows);put('¹ 아세트산 무수물     ² 살리실산의 211°C는 20 mmHg에서 측정한 값. 상태 비교는 상압 기준.',9,gray,before=6)
  if i==1:
   d.add_picture('report/access.png',width=Cm(16))
   put('살리실산의 3D 좌표를 평면에 투영한 그림과 충돌이 없는 방향의 비율   ·   수소 포함',9,gray)
   table([['산소 위치','1.2 Å','1.4 Å','1.6 Å']]+[[label]+[r['free']+' / '+r['total'] for r in ds[j:j+3]] for label,j in [('페놀성 O10',0),('카복실기 O3',3)]])
  if i==2:
   rows=[['실행 방식','본문 글자 수','길이 준수','수치 포함']]
   for k,n in [('solar','OpenCode'),('pi','Pi 경유'),('review','OpenCode 검수')]:
    v=audit[k];rows.append([n,str(v['chars']),str(v['length_ok'])+' / 15',str(len(v['body']))+' / 6'])
   table(rows);put('공백 포함 본문 기준   ·   문단당 100~150자   ·   지정한 여섯 수치의 문자열 일치 여부',9,gray,before=6)
  for h,v in x['sections']:
   put(h,11.5,teal,True,after=3,before=5);put(v,10.5,after=4)
  put([epi_source+'   ·   results/epi.json   ·   비교 온도 출처 [1]',dist_source+'   ·   results/salicyl.mol, ds.csv','Solar Pro 4   /   OpenCode 1.19.6 · Pi 1.10.0   /   results/audit.json, comparison.json'][i],9,gray,before=5)
d.core_properties.author='Solar Pro 4';d.core_properties.title=a['title'];d.save('report/report.docx')
