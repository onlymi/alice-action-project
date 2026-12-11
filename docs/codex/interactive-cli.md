# CX Queue 적용 안내

이 패치는 기존 업로드된 라우터를 기반으로 합니다. 현재 프로젝트의 추가 변경사항이 있다면 diff로 병합하세요. 기존 연구 파일, AGENTS.md, routing-policy.md, model-routing.md, start_ollama는 변경하지 않습니다. routing.json은 기존 업로드본에 queue 설정 및 policy_path만 반영한 버전입니다. 이미 최신 설정이 있다면 해당 두 부분만 병합하세요. task_planner.py는 기존 업로드본과 동일합니다.

## 설치

프로젝트 루트에 상대 경로를 유지해 파일을 복사합니다. 기존 테스트 디렉터리를 통째로 교체하지 마세요.

```bash
chmod +x cx
.venv/bin/python -m pip install prompt_toolkit==3.0.53 wcwidth==0.9.6
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -s tests/codex_tests -p 'test_cx_queue.py' -v
```

pyproject.toml, requirements.txt는 사용자 제공본을 기준으로 기존 핀을 보존합니다. 이미 두 패키지를 추가했다면 다시 교체할 필요가 없습니다.

## 실행

```bash
# 터미널 1
./start_ollama
# 터미널 2: 입력 대기 모드 (기존 세션 재개, 명시적 세션 없음 오류 시 신규 생성)
./cx --interactive
# 또는 current.md를 즉시 실행하고 추가 요청 입력 가능
./cx --interactive -f prompts/current.md
# 또는 기존 세션으로 직접 요청
./cx --interactive "코드 수정해줘"
```

기존 `./cx`, `--dry-run`, 템플릿 및 비대화형 실행은 유지합니다. 대기열 모드의 bare 실행은 명시적 입력을 기다립니다. `/load`는 current.md를 등록합니다. `--interactive`는 항상 JSON 비대화형 실행으로 상세 토큰을 기록합니다. `--confirm`/`--dry-run`과 조합할 수 없습니다. `--profile`, `--no-planner`, `--single`은 대기열 전체의 각 요청에 적용됩니다. 최초 템플릿만 템플릿 정책을 적용합니다.

| 키 / 명령 | 동작 |
|---|---|
| Enter / Tab | 입력 요청 등록 (작업 중에도 가능) |
| Shift+← | 빈 입력창에서 마지막 미실행 요청 불러오기 |
| Enter / Tab (수정 중) | 수정 저장 및 원래 순서 유지 |
| Ctrl+C (수정 중) | 수정 취소 및 원문 복원 |
| Ctrl+C (일반 입력 중) | 입력 지우기 |
| Ctrl+C (빈 입력창) / /stop | 실행 취소 요청 및 대기열 일시 중단 |
| /queue | 대기 요청 표시 |
| /remove N | N번째 대기 요청 삭제 |
| /clear | 대기 요청 전체 삭제 (현재 실행 유지) |
| /continue | 실패/취소한 요청을 재시도하지 않고 남은 요청 실행 |
| /load | current.md 등록 |
| /exit | 실행 중 작업 및 대기 요청이 없을 때 종료 |

슬래시 명령은 Enter로 실행합니다. Tab은 프롬프트 등록 전용입니다. 대기 요청은 실행 직전에 분류됩니다. 수정 중에는 후속 요청의 실행을 보류합니다. 수정된 템플릿 요청은 일반 자연어 요청으로 다시 분류합니다. 대기열은 메모리에만 저장되므로 프로세스 종료 시 유지되지 않습니다. 완료 판정은 Codex 이벤트와 모델의 성공 마커를 사용하므로 실제 작업 정확성까지 보장하지 않습니다. 실패한 요청의 남은 하위 단계는 자동 재실행되지 않습니다. 취소는 이미 발생한 파일 수정 등을 되돌리지 않습니다.

## 검증 범위 및 한계

Python 문법, 모의 JSON 프로세스, FIFO, Shift+Left ANSI 키 입력, 수정 취소, 동일 세션 및 모델 전환, 실패 중단과 프로세스 취소를 검사했습니다. 실제 Mac 터미널 키 전달, Codex CLI 및 Ollama 모델 호출, 실시간 승인 UI는 검증하지 않았습니다. 비대화형 모드이므로 대화형 승인 요청은 지원하지 않으며 기존 보안 설정을 완화하지 않습니다. Mac 터미널이 Shift+Left를 애플리케이션으로 전달해야 합니다. 실제 모델 및 CLI 버전 호환성은 로컬에서 확인하세요.

## 세션 및 출력
기본 대화형 모드는 최근 세션을 먼저 재개합니다. 세션 없음 진단이 명확하고 작업 시작 이벤트가 없을 때만 한 번 새 세션으로 실행합니다. `--new`는 강제 신규, `--session ID`는 지정 세션이며 실패 시 자동 전환하지 않습니다. 일반 `./cx` 동작은 유지합니다. 명령, 제한된 출력, 종료 코드, 파일 변경, 모델 완료 보고 및 토큰을 표시합니다. 출력은 일부 민감정보 패턴을 가리지만 완전한 비밀 탐지는 보장하지 않습니다. 실제 CLI 오류 문구는 버전에 따라 다를 수 있습니다.
