from review import *
raw=invoke('bonus.md 지침을 읽고 bonus_evidence.txt 근거만으로 추가 분석 3쪽을 집필해. 도구 사용과 파일 작성 금지. 최종 메시지에 반드시 JSON 전체를 직접 반환해.', ['skill/synthesis-report/bonus.md','results/bonus_evidence.txt'])
save('bonus_raw',dict(model=model,raw=raw))
d=parse(raw)
assert len(d['pages'])==3 and all(len(x['sections'])==3 for x in d['pages'])
save('bonus',d)

