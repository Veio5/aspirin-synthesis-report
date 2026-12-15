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
 put(x['lead'],12,teal,True,after=12)
 if i<2:
  d.add_picture('report/'+['route','options'][i]+'.png',width=Cm(16.4))
  put(['살리실산과 아세트산 무수물의 반응   |   생성물 아스피린과 부산물 아세트산','아세틸 공급원 후보   |   A 아세트산 무수물     B 염화아세틸     C 아세트산     ·     수치는 전개 확률'][i] if aspirin else ['RDKit reaction','Route alternatives'][i],9,gray,after=4)
 rows=json.loads(P('results/tables.json').read_text(encoding='utf-8-sig'))[i]
 if rows:table(rows)
 
 for h,v in x['sections']:
  put(h,12,teal,True,after=3,before=7);put(v,10.8,after=5)
 for ref in json.loads(P('results/sources.json').read_text(encoding='utf-8-sig'))[i]:put(ref,9,gray,before=6)
d.core_properties.author='Solar Pro 4';d.core_properties.title=a['title'];d.save('report/report.docx')


