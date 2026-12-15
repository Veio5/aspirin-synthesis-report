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
