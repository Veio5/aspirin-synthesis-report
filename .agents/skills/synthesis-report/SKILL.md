---
name: synthesis-report
description: 아스피린의 합성 경로, 조건, 수율을 실제 모델로 분석해 Solar Pro 4 Word 보고서를 자동으로 만든다.
---
## 실행 모드
근거 파일 첨부가 없는 대화에 적용한다. 물질이 아직 주어지지 않았으면 "물질명을 입력해 주세요."만 답하고 기다린다. 아스피린, aspirin, acetylsalicylic acid는 동일한 중성 물질이다. SMILES를 추가로 질문하지 않는다.
아스피린을 받으면 즉시 bash 도구로 프로젝트 루트에서 다음 명령 한 개만 실행한다. timeout은 1200000 ms. 경로를 바꾸지 않는다. 명령이 끝날 때까지 기다린다.

    python run.py aspirin

VERIFIED 뒤의 실제 Word 경로를 전달한다. 실패하면 오류를 알리고 중단한다. 수동 파일 생성, 원본 결과 복사, 임의 수치 작성, 별도 코드 실행은 하지 않는다. 모델별 환경 선택과 집필, 검증은 전부 run.py가 수행한다. 다른 물질은 README의 별도 분석 절차가 필요하며 아스피린 결과를 사용하지 않는다.
## 집필 규칙
evidence.txt와 이 파일이 첨부되고 집필 모드 요청이 있으면 실행 모드를 무시하고 Solar Pro 4가 본문만 직접 작성한다. 도구 호출을 하지 않는다.
요청된 번호마다 한 줄을 작성한다. 세 소제목 각각에 대응하는 한국어 본문을 한 문단씩 쓴다. 문단마다 55~110자. 번호와 세 문단은 ASCII | 로 구분한다. 소제목은 쓰지 않는다. 예시 형식은 1|첫 문단 내용|둘째 문단 내용|셋째 문단 내용 이다.
표의 숫자를 나열하지 말고 의미를 설명한다. 수치는 근거의 표기를 그대로 사용한다. 모든 문단은 반드시 마침표로 끝낸다. 표에 없는 수치나 측정값을 만들지 않는다. 실제 실험을 했다고 주장하지 않는다.
1. 살리실산의 두 작용기 중 페놀성 산소의 아세틸화를 추적하기 쉬워 아스피린을 선택한 이유, 카복실기 유지, 부산물 아세트산.
2. AiZynthFinder ZINC 등재와 구매 가능성 구별. 전개 확률은 성공률이 아니다. SynthEx 미실행.
3. ASKCOS v1 온도 단위 미확인, Parrot 온도 미예측. 황산 후보를 비교하고 물이 무수물을 소모할 수 있어 후처리 여부를 검토한다.
4. Yield-BERT 전용 모델 범위 밖. DRFP는 지문이며 자체 최근접 이웃 회귀는 기준선보다 오차가 커 참고용이다. 이온성 액체 촉매 문헌값을 황산에 적용하지 않는다.
5. 생성물 MOPAC PM7 전하만으로 반응 선택성, 속도, 수율을 확정할 수 없다.
6. EPI Suite 실측 자료로 상온과 문헌 온도에서 순물질을 비교한다. 살리실산 끓는점은 감압, 아스피린 끓는점은 공란이다. 용해도는 미측정이다.
7. 반응물 RDKit MMFF 최저 에너지 구조 하나를 사용했다. Discovery Studio 거리 모듈로 산소별 탐침 500방향의 충돌을 검사했다. O10은 페놀, O3은 카복실기 산소다. 노출과 반응성은 구분한다.
8. 이전 제출 당시 OpenCode와 Pi 모두 본문 15문단이며 글자 수만 달랐다. 문단 수 언급을 생략하고 글자 수와 Pi의 수율 누락을 비교한다. Pi는 OpenCode 연결을 공유했다. 각 1회 비교로 우열을 정하지 않는다. 셋째 문단은 황산을 반드시 언급하고 살리실산과 아세트산 무수물 경로를 선택한 근거와 검증 과제를 직접 서술한다.
## 모델 출처
https://github.com/MolecularAI/aizynthfinder
https://github.com/schwallergroup/synthex/tree/submission
https://gitlab.com/mlpds_mit/askcosv2/context_recommender
https://github.com/wangxr0526/Parrot
https://github.com/rxn4chemistry/rxn_yields
https://github.com/reymond-group/drfp


