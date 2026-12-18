# 아스피린 합성 경로와 조건 비교

[제출 Word](report/report.docx) · [제출 PDF](report/report.pdf) · [실행 스킬](.agents/skills/synthesis-report/SKILL.md) · [집필 규칙과 모델 출처](skill/synthesis-report/SKILL.md)

## Windows에서 처음 실행하기

아스피린 재현용이다. Windows 10/11 x64에서 GitHub의 **Code → Download ZIP**으로 받은 뒤 압축을 풀고 쓰기 가능한 짧은 경로(예: D:\aspirin)에 둔다. Git, Python, Node, Word, OpenCode를 따로 설치할 필요가 없다. Word 문서를 열 때는 DOCX 뷰어가 필요하다.

**가장 간단한 방법**은 START.cmd를 더블클릭하는 것이다. 초기 설치 뒤 아스피린 분석과 Solar Pro 4 집필이 시작된다. 완료 시 VERIFIED 뒤의 runs/실행번호/report/report.docx가 이번 결과이다. 루트의 report 폴더에는 최초 제출본이 있다.

**교수님이 직접 스킬을 호출하는 경우**에는 OPEN-SKILL.cmd를 더블클릭한다. 동일한 자동 설치 후 OpenCode가 열린다. 첫 메시지에 “synthesis-report 스킬을 호출해 줘”, 다음 메시지에 “아스피린”을 입력한다. 작업 폴더의 명령 실행 허용을 묻는 경우에는 실행 명령을 확인한다.

- 인증이 없다면 [Upstage Console](https://console.upstage.ai/)에서 발급한 본인의 API 키를 설치 후 표시되는 비공개 입력란에 입력한다. 입력 내용은 화면에 표시되지 않는다. 이 실행기는 키를 프로젝트에 저장하지 않는다. 기존 OpenCode Upstage 로그인 또는 UPSTAGE_API_KEY도 사용할 수 있다. 키를 채팅이나 GitHub에 올리지 않는다. Solar Pro 4 사용 권한과 잔액이 필요하며 페이지별 집필·재시도에 따라 호출 비용이 발생한다.
- 첫 실행은 수 GB의 다운로드 및 설치가 필요하다. 여유 공간 15GB 이상을 권장한다. PyPI, GitHub, GitLab, Zenodo, Figshare, Google Drive, Dropbox, npm, Upstage 연결이 필요하다. 학교 보안 정책으로 스크립트 또는 외부 다운로드가 차단되면 관리자에게 문의한다.
- 저장 위치는 %LOCALAPPDATA%\AspirinLab\v1 이다. 전용 uv, Python 3.8.20/3.12.11, 가상환경 5개, OpenCode, MOPAC, 예측 모델 코드와 가중치를 설치한다. 윈도우 기본 curl.exe와 tar.exe, PowerShell을 사용한다. 기존 Python과 시스템 PATH에는 설치하지 않는다. 설치가 중단되면 같은 실행기를 다시 연다. 손상된 설치를 재검사하려면 아래 설치 전용 명령을 사용한다.
- 실제 실행 모델은 AiZynthFinder, ASKCOS v1, Parrot 및 DRFP 기반 별도 회귀다. SynthEx 및 Yield-BERT는 이번 경로에 쓰이지 않아 설치하지 않는다. 최신 버전으로 자동 변경하지 않으며 배포 파일의 출처와 SHA-256은 [assets.json](setup/assets.json)에 있다. 각 프로그램은 해당 배포처의 라이선스를 따른다.
- **자동 설치 모드의 추가 분석**은 MOPAC PM7을 새로 계산한다. EPI Suite와 Discovery Studio 설치나 이용약관 동의를 대신하지 않는다. EPI Suite의 기존 실측 5개 레코드(inputs/epi-reference.json)를 사용하고, Discovery Studio에서 사용한 구면 탐침 검사를 Python으로 다시 계산한다. 보고서 6~7쪽의 출처와 results/methods.json에서 구분할 수 있다. 과거 하네스 비교 역시 기록을 사용한다. 두 응용 프로그램을 이미 보유한 원래 분석 환경에서는 아래의 수동 실행 경로로 직접 계산할 수 있다.

### 설치만 실행하기

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File setup/start.ps1 -InstallOnly
~~~

설치만으로는 Solar에 요청을 보내지 않는다. 다른 캐시 위치는 ASPIRIN_HOME 환경변수로 지정한다. 파일 다운로드 오류가 계속되면 setup/assets.json의 공식 URL과 해시를 확인한다. 설치가 확인된 후 다시 실행하면 이미 준비된 환경을 사용한다.

### 기존 수동 설치 환경에서 실행하기

이전 방식인 python run.py 아스피린도 유지했다. Python 3.11 이상과 python-docx, OpenCode Upstage 인증, 사용자 홈의 organic-synthesis 아래 모델별 .venv 환경과 체크포인트, MOPAC이 필요하다. SYNTH_MODELS, MOPAC_EXE, DS_PERL로 경로를 지정할 수 있다. 수동 모드에서는 EPI Suite DB와 BIOVIA Perl이 있으면 직접 사용한다.

### 데이터가 만들어지는 과정

실행마다 빈 디렉터리를 사용한다. 경로 탐색 통계는 전체 탐색 기준이고 routes.json은 선택된 경로만 담는다. 실제 예측과 계산 출력을 검증하고 표를 코드로 만든다. Solar Pro 4는 스킬과 이번 실행의 evidence.txt를 읽고 본문을 쓴다. 숫자와 형식을 확인해 빠진 쪽만 최대 5회 시도 내에서 다시 요청한다. JSON 직렬화는 Python이 수행한다. logs/writer-*.txt와 Word의 본문 24개가 일치하고 표와 그림을 검사한 다음 verified.json을 남긴다. 기계적 검사는 해석의 정확성까지 보장하지 않는다.

inputs의 MOPAC 초기 좌표, 인용 자료, 과거 하네스 비교 집계는 고정 입력이다. 8쪽 하네스 결과는 당시 실험 기록이며 새 실행에서 Pi를 재호출하지 않는다. 이전 결과를 복사해 예측으로 쓰지 않는다. 제출 당시의 비교용 스킬은 legacy-writing.md에 보존했다.

## 이전 제출본을 검산하는 방법

OpenCode에서 upstage/solar-pro4가 SKILL.md와 evidence.txt를 읽고 본문을 작성했다. author.json은 호출 모델, 시각, 원문이다. solar.json은 JSON 형식만 정리한 결과다. 표와 그림은 별도 데이터이며 본문은 직접 편집하지 않는다. 문체나 오류는 스킬을 조정한 뒤 다시 생성한다. 실험을 수행하지 않았다.

## 제출본 재생성
Windows PowerShell에서 저장소 루트로 이동한다. Python 3.11 이상과 python-docx가 필요하다. 아래 첫 두 명령만으로 보관된 Solar 결과에서 Word를 만들 수 있다. 기존 문서를 보존하려면 사본에서 실행한다.

~~~powershell
$p='skill/synthesis-report/scripts'
python "$p/word.py"
~~~

새로 집필하려면 OpenCode에서 Upstage 인증을 완료하고 opencode models에 upstage/solar-pro4가 있는지 확인한 뒤 아래를 실행한다. 인증 정보는 저장소에 넣지 않는다. 이 명령은 제출 당시의 스킬과 근거 파일을 모델에 전송한다. 문장과 페이지 수는 달라질 수 있다. 결과의 숫자와 표를 대조한 후 Word에서 PDF로 내보낸다.

~~~powershell
python "$p/solar.py"
python "$p/word.py"
~~~

## 신규 물질과 모델 재실행
저장소 전체를 별도 작업 폴더에 복사하고 skill/synthesis-report 폴더를 별도 분석용으로 보관한다. 프로젝트 루트에서 synthesis-report를 호출하고 물질명과 표준 SMILES를 입력한다. 에이전트가 다음 단계를 진행한다. 스크립트만으로 임의 물질의 문헌이나 화학적 적합성을 판단하지 않는다.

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
