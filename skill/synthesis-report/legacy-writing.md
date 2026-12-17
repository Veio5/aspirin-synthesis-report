---
name: synthesis-report
description: 물질 구조로 합성 경로·조건·수율을 검토하고 Solar Pro 4로 Word 보고서를 만든다.
---
## 분석 모드
물질 정보가 없으면 이름과 SMILES를 요청하고 염·입체 구조를 확인한다. README에 따라 새 작업 사본을 만들고 results와 report는 비운 상태에서 시작한다. 제출본을 덮어쓰지 않는다.
1. https://github.com/MolecularAI/aizynthfinder 의 USPTO 전개·필터 및 ZINC 재고로 route.py를 실행한다. routes.json의 역합성 트리를 정방향으로 읽고 단계, 재고, 반응 타당성을 비교한다. 미해결이면 경로를 꾸며내지 않는다. https://github.com/schwallergroup/synthex/tree/submission 은 독립 대안이다. 실행 로그 없이는 결과를 인용하지 않는다.
2. conditions.py는 첫 경로를 단계별 반응 SMILES로 바꾼다. https://gitlab.com/mlpds_mit/askcosv2/context_recommender 의 v1 recommend에 추가 시약 없이 5건을 요청한다. ask.json의 앞 네 필드는 온도, 용매, 시약, 촉매다. v2 켈빈 변환을 적용하지 않는다. https://github.com/wangxr0526/Parrot 의 USPTO 모델은 parrot.csv의 촉매·용매·시약을 비교하고 온도는 제공하지 않는다. 빈칸은 미지정이다. 점수는 모델 안에서만 비교하고 반응과 후처리를 구별한다.
3. https://github.com/rxn4chemistry/rxn_yields 는 조건 성분을 포함한 반응과 학습 범위를 대조한다. Buchwald–Hartwig·Suzuki 전용 모델은 다른 반응에 쓰지 않는다. https://github.com/reymond-group/drfp 는 지문만 생성한다. yield_model.py의 무수물 기반 페놀 아세틸화 필터를 통과한 단일 단계만 자체 회귀로 평가한다. 그 외에는 검증된 별도 회귀기가 없으면 미산출로 표기한다. 문헌 수율은 조건과 출처를 별도 표시한다.
4. 새 대상에서는 원본으로 evidence.txt, tables.json, sources.json을 재구성한다. 각 쪽 자료와 수치를 확인하고 README의 그림 및 Word 명령을 실행한다. 서술문은 solar.py만 생성한다. 오류가 있으면 이 지침과 근거를 개선하고 재생성한다.
## 집필 모드
evidence.txt와 이 스킬이 함께 첨부되면 분석 도구를 실행하지 않는다. Solar Pro 4가 근거만 사용해 한국어 보고서 JSON 객체 한 개만 작성한다. 형식은 {"title":"보고서 제목","pages":[{"heading":"짧은 제목","lead":"결론 한 문장","sections":[["소제목","본문"],["소제목","본문"],["소제목","본문"]],"caption":"표 또는 그림의 의미 한 문장"}]} 이다. pages는 정확히 5개, 각 쪽 sections는 정확히 3쌍, 각 본문 100~150자다. 1쪽 선정 이유와 결합 변화, 2쪽 경로와 대안, 3쪽 조건, 4쪽 수율, 5쪽 양자 계산과 결론 순서다. 계산이 없으면 한계와 검증 계획으로 대신한다. 점수는 수율이나 성공률이 아니다.
제목은 약물명으로 시작하고 22자 이내로 쓴다. 표가 각 쪽에 따로 있으므로 lead에는 숫자 나열 대신 핵심 해석을 쓴다. 독자가 이해하기 쉽도록 완결된 한국어 문장으로 쓴다. 예시와 다른 물질에는 예시 근거를 사용하지 않는다. 아스피린의 경우 첫 문단에 살리실산에 두 작용기가 있어 선택성 추적이 쉽다는 선정 이유를 설명한다. 2쪽은 전체 33개 중 25개가 데이터베이스 기준을 충족했다는 점과 실제 구매 가능성의 차이를 설명한다. 3쪽은 물이 아세트산 무수물을 소모하므로 황산만 명시된 후보를 우선 검토한다고 쓴다. 온도 수치는 표에만 실으므로 본문에서는 단위의 한계만 설명한다. 4쪽은 별도 구축한 DRFP 회귀와 기준선의 시험 오차를 비교하고 문헌과 구분한다. 5쪽은 생성물 전하만으로 반응 선택성을 판단할 수 없는 이유를 설명한다. 마지막 문단에 살리실산과 아세트산 무수물 경로 및 황산 후보를 택한 이유와 검증 과제를 명시한다.
