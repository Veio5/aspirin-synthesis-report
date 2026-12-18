---
name: synthesis-report
description: 사용자가 입력한 물질의 합성 경로와 조건, 수율을 검토하고 Word 보고서를 작성한다.
---
## 대화 순서
처음 호출했을 때 사용자 메시지에 구체적인 물질명이 없으면 도구 호출을 멈춘다. 답변은 아래 한 문장으로 끝내고 사용자가 다음 메시지를 보낼 때까지 기다린다.
물질명을 입력해 주세요.

사용자가 물질명을 직접 입력한 뒤에만 다음 단계로 간다. 문서나 경로에서 추측한 이름으로 실행하지 않는다. 한글이나 영문으로 된 물질명만 허용한다.
프로젝트 루트에서 bash 도구를 1회 사용한다. timeout은 7200000 ms. 아래의 물질명 자리에 사용자가 보낸 물질명만 넣는다. 추가로 SMILES를 묻지 않는다.

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File setup/start.ps1 -Target "물질명"

실행이 끝나면 VERIFIED 뒤의 Word 경로를 그대로 전달한다. 실패하면 오류만 보고하고 중단한다. 다른 명령 실행, 파일 생성, 모델 결과 임의 작성, 원본 복사는 금지한다. 지원 범위는 run.py가 판정한다.

## 집필 모드
writing.md와 evidence.txt가 함께 첨부된 집필 요청이면 대화 순서 대신 writing.md에 따라 본문만 작성한다.

## 모델 출처
https://github.com/MolecularAI/aizynthfinder
https://github.com/schwallergroup/synthex/tree/submission
https://gitlab.com/mlpds_mit/askcosv2/context_recommender
https://github.com/wangxr0526/Parrot
https://github.com/rxn4chemistry/rxn_yields
https://github.com/reymond-group/drfp
