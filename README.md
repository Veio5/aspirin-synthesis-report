# 아스피린 합성 경로와 조건 비교
[Word](report/report.docx) · [PDF](report/report.pdf) · [스킬](skill/synthesis-report/SKILL.md)

OpenCode에서 upstage/solar-pro4가 SKILL.md와 evidence.txt를 읽고 본문을 작성했다. author.json은 호출 모델, 시각, 원문이다. solar.json은 JSON 형식만 정리한 결과다. 표와 그림은 별도 데이터이며 본문은 직접 편집하지 않는다. 문체나 오류는 스킬을 조정한 뒤 다시 생성한다. 실험을 수행하지 않았다.

## 제출본 재생성
Windows PowerShell에서 저장소 루트로 이동한다. Python 3.11 이상과 python-docx가 필요하다. 아래 첫 두 명령만으로 보관된 Solar 결과에서 Word를 만들 수 있다. 기존 문서를 보존하려면 사본에서 실행한다.

~~~powershell
$p='skill/synthesis-report/scripts'
python "$p/word.py"
~~~

새로 집필하려면 OpenCode에서 Upstage 인증을 완료하고 opencode models에 upstage/solar-pro4가 있는지 확인한 뒤 아래를 실행한다. 인증 정보는 저장소에 넣지 않는다. 이 명령은 스킬과 근거 파일을 모델에 전송한다. 문장과 페이지 수는 달라질 수 있다. 결과의 숫자와 표를 대조한 후 Word에서 PDF로 내보낸다.

~~~powershell
python "$p/solar.py"
python "$p/word.py"
~~~

## 신규 물질과 모델 재실행
저장소 전체를 별도 작업 폴더에 복사하고 skill/synthesis-report 폴더를 프로젝트의 .agents/skills 아래에도 복사한다. 프로젝트 루트에서 synthesis-report를 호출하고 물질명과 표준 SMILES를 입력한다. 에이전트가 다음 단계를 진행한다. 스크립트만으로 임의 물질의 문헌이나 화학적 적합성을 판단하지 않는다.

1. 새 대상이면 비어 있는 results, report 폴더를 쓴다. 원본 예시의 표와 수치를 재사용하지 않는다. 모델별 저장소와 커밋은 SKILL.md와 results/versions.txt 참조. 가중치와 환경은 포함하지 않았다. 각 저장소의 문서대로 .venv를 구성한다. 테스트 환경은 AiZynthFinder와 DRFP Python 3.12, ASKCOS와 Parrot 3.8이다. 경로는 아래 $m 하위에 저장소 이름 그대로 둔다.
2. AiZynthFinder의 공개 USPTO ONNX, 템플릿, 필터, ZINC 재고를 data/config.yml에 로컬 절대경로로 설정한다. ASKCOS는 app/resources/models/context/v1, Parrot은 outputs/Parrot_train_in_USPTO_Condition_enhance와 USPTO_condition_final 매핑 파일을 준비한다. Windows에서 Parrot 원본에는 results/parrot.patch를 git apply로 한 번 적용한다. DRFP data에 uspto_yields_above.csv, uspto_yields_below.csv가 필요하다.
3. 아래 예시의 SMILES를 바꾼다. 50회 또는 60초 제한으로 탐색한다. 무작위 탐색 결과는 달라질 수 있다. 첫 경로가 미해결이면 중단하고 미해결 원인을 기록한다. 다단계는 input.txt의 모든 반응을 확인한다. conditions.py의 두 종료 코드가 모두 0인지 확인한다. 구조 그림은 최종 단계와 각 후보의 첫 전구체를 그리므로 다단계는 단계별로 추가하고 공급원 순서를 검토한다.

~~~powershell
$m="$HOME/organic-synthesis"
$p='skill/synthesis-report/scripts'
$env:PYTHONUTF8='1'
& "$m/aizynthfinder/.venv/Scripts/python.exe" "$p/route.py" "$m/aizynthfinder/data/config.yml" 'CC(=O)Oc1ccccc1C(=O)O'
python "$p/conditions.py" $m
& "$m/aizynthfinder/.venv/Scripts/python.exe" "$p/figures.py"
& "$m/drfp/.venv/Scripts/python.exe" "$p/yield_model.py" "$m/drfp/data"
~~~

4. 수율은 특허 반응의 단일 단계 페놀 O-아세틸화 후보만 대상으로 한다. 무수물 포함, 페놀 OH 감소, 아릴 아세테이트 증가를 요구한다. 목표 생성물 문자열을 제외하고 생성물별 첫 행을 남긴다. 구조 유사체 중복이나 다른 동시 변환은 남을 수 있다. 원래 train/test 구분을 유지한다. DRFP 지문 Tanimoto 상위 5건 평균을 학습 중앙값 기준과 비교한다. 시험 MAE가 더 크므로 수율은 탐색값으로만 쓴다. 조건별 수율이나 실험 신뢰구간으로 사용하지 않는다.
5. 아스피린은 수업 예제 좌표로 results에서 mopac aspirin.mop를 실행했다. 새 분자에는 새 좌표와 원자 번호가 필요하다. 결과가 없으면 생략한다. 문헌 [Ni 등](https://doi.org/10.3390/ijms232112877)은 별도 촉매 조건이다.
6. 에이전트가 results/evidence.txt에 검증된 근거를 정리한다. tables.json은 5쪽 각각의 행 배열(첫 행은 열 이름, 표가 없으면 빈 배열), sources.json은 각 쪽 출처 문자열 배열 5개다. UTF-8로 작성하고 다른 대상의 설명과 수치가 없는지 확인한다. 그 뒤 위의 Solar 집필과 Word 변환을 실행한다. 실패한 모델과 단위 불명 항목을 그대로 기록한다.

## 추가 분석 재현 (6~8쪽)
본편 SKILL.md는 두 하네스에 동일하게 제공했다. 별도 집필 지침은 skill/synthesis-report/bonus.md이다. 보관된 분석에는 아래 추가 프로그램 설치가 필요 없다. python-docx로 word.py를 실행하면 results/bonus.json이 있는 경우 추가 3쪽이 붙는다. 새 물질에는 아스피린 전용 추가 데이터를 복사하지 않는다.

- EPI Suite 4.11의 EXP_MBVP.DB에서 CAS로 찾아 9개 필드를 읽었다. 순서는 CAS, 이름, MP, BP, BP 압력, 증기압, 온도, 구분, 증기압 출처다. MPBPWIN 추정값이 아닌 내장 실측 레코드다. 미수록은 0으로 치환하지 않는다.
- prepare.py가 3D 구조를 만든다. Discovery Studio Visualizer 2025의 내장 Perl 모듈 MdmDiscoveryScript에서 원자 간 거리를 계산한다. 살리실산의 수소를 포함하고 반지름은 C 1.70, O 1.52, H 1.20 Å로 설정했다. 각 산소에서 피보나치 구면 500개 방향에 탐침 중심을 놓고 다른 원자와 겹치지 않는 비율을 구했다. 정적 노출 지표이며 반응 확률이 아니다. salicyl.mol을 Visualizer에서 열어 원자 순서를 대조할 수 있다. 그림은 좌표 투영이며 화면 캡처가 아니다.
- OpenCode 단독과 Pi를 통한 Solar 호출을 비교했다. Pi 경로는 API 키를 복제하지 않고 임시 루프백 어댑터에서 Pi의 시스템 지침 중 앞부분과 동일 사용자 요청, 스킬과 근거를 OpenCode에 전달했다. 두 경로는 같은 백엔드를 공유한다. Pi 도구·세션·확장 로딩은 껐다. 검수 조건은 직접 작성본에만 한 차례 적용했다. 숫자 검사는 75.98, 14.02, 11.80, 88.7, 0.679740, 0.670810의 문자열을 각 본문에서 찾는다. 이는 과학적 타당성이나 표현의 정확도를 측정하지 않는다. comparison.json에는 입력 파일 해시, audit.json에는 집계가 있다.
- 실제 재실행은 사본에서 아래 순서를 따른다. npm 설치는 별도 작업 디렉터리를 사용하며 기본 실행 환경과 별개다. 보관된 결과만 검산하려면 audit.py만 실행한다. 원자료가 달라지면 에이전트가 bonus_evidence.txt를 갱신하고 bonus.py로 다시 집필한다.

~~~powershell
$p='skill/synthesis-report/scripts'
$m="$HOME/organic-synthesis"
$env:PYTHONUTF8='1'
& "$m/aizynthfinder/.venv/Scripts/python.exe" "$p/prepare.py"
& 'C:\Program Files\BIOVIA\Discovery Studio 2025\bin\perl.bat' "$p/access.pl"
& "$m/aizynthfinder/.venv/Scripts/python.exe" "$p/plot.py"
npm.cmd install --prefix ../pi-run --ignore-scripts @earendil-works/pi-coding-agent@1.10.0
python "$p/pi_run.py" ../pi-run/node_modules/@earendil-works/pi-coding-agent/dist/bundle/cli.js
python "$p/review.py"
python "$p/audit.py"
python "$p/bonus.py"
python "$p/word.py"
~~~
