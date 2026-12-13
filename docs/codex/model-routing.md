# Codex 작업별 모델 선택 기준

## 1. 기본 운영 원칙

- Codex 사용량 절감과 연구 코드의 정확성 유지를 목표로 합니다.
- 모든 Codex 모델의 Reasoning Effort는 `low`로 유지합니다.
- 작업의 주제가 아니라 실제 수행 행동과 난이도를 기준으로 모델을 선택합니다.
- 로컬 Qwen Planner가 자연어 요청을 분리하고 적절한 모델을 선택합니다.
- 작업을 수행하기에 충분한 최소 모델을 사용합니다.
- 연속된 동일 모델 작업은 통합하고 실행 순서와 의존관계를 유지합니다.
- 작업 분리가 불명확하면 단일 작업으로 처리합니다.
- Planner 실패 시 보수적인 키워드 기반 분류를 사용합니다.
- 모델 선택과 실제 작업 실행 권한은 별개이며, `AGENTS.md`의 규칙을 준수합니다.

## 2. 모델 프로필

| 프로필 | 모델 ID | Effort | 주요 역할 |
|---|---|---|---|
| `economy` | `gpt-6-luna` | Low | 단순 실행 및 가공 |
| `balanced` | `gpt-6.1-terra` | Low | 기존 코드 이해·수정·구현 |
| `standard` | `gpt-6.2-sol` | Low | 새로운 설계·분석·검증 |
| `advanced` | `gpt-6.3-astra` | Low | 명시적으로 요청한 고급 연구 보고서 |

## 3. 작업별 모델 선택 기준

### 3.1 Git 및 프로젝트 관리

| 작업 | 추천 모델 |
|---|---|
| Git 상태·변경사항 단순 확인, 커밋 메시지 작성 | Luna Low |
| 명시적으로 요청된 단순 Push | Luna Low |
| 불필요한 파일 목록 확인, 단순 `.gitignore` 수정 | Luna Low |
| 파일명·경로 변경, 파일 복사·이동 | Luna Low |
| 안전한 Git 커밋, 변경사항 검토 및 커밋 분리 | Terra Low |
| 개인정보·인증 정보 검사 및 Git 추적 해제 | Terra Low |
| Git 충돌 해결, 프로젝트 폴더 구조 변경 | Terra Low |
| 프로젝트 전체 구조 재설계 | Sol Low |
| 복잡한 보안 문제 및 취약점 분석 | Sol Low |

### 3.2 설정 및 Agent Harness

| 작업 | 추천 모델 |
|---|---|
| JSON 설정값·하이퍼파라미터 변경, 설정 파일 복제 | Luna Low |
| Markdown 오타·형식 수정, 단순 프롬프트 수정 | Luna Low |
| 라우팅 키워드·Planner 설정 변경, 사용량 단순 집계 | Luna Low |
| 새로운 설정 항목 및 설정 로더 구현 | Terra Low |
| `requirements.txt`, `pyproject.toml` 관리 | Terra Low |
| 라우터 구현·오류 수정, API 연동 및 JSON 검증 | Terra Low |
| Agent 문서 정리·중복 제거, 테스트 코드 작성 | Terra Low |
| 다중 작업 실행 및 세션 관리 구현 | Terra Low |
| Agent 규칙 설계·검증, Harness 구조 설계 | Sol Low |
| 모델 분류 정확도·사용량·캐시 효율 분석 | Sol Low |

### 3.3 데이터 처리

| 작업 | 추천 모델 |
|---|---|
| CSV 개수 확인·단순 집계·열 이름·형식 변경 | Luna Low |
| 데이터 목록 정리, 기존 데이터 분할 스크립트 실행 | Luna Low |
| 데이터셋 기초 통계 계산 | Terra Low |
| 데이터 전처리·검증·분할 코드 구현 및 수정 | Terra Low |
| 확정된 Working Hand 판별 규칙 구현 | Terra Low |
| 새로운 데이터 분할 및 Working Hand 판별 방법 설계 | Sol Low |
| Real/Sim 통합 설계, 데이터 분포 차이 분석 | Sol Low |
| 데이터 누수 검증 | Sol Low |

### 3.4 특징 추출

| 작업 | 추천 모델 |
|---|---|
| 특징 이름·목록·설정값 변경, 기존 함수 호출 | Luna Low |
| 확정된 특징 수식 및 계산 로직 구현 | Terra Low |
| 기존 계산식 수정, 리팩토링·오류 수정·단위 테스트 | Terra Low |
| 새로운 특징 설계 및 발굴 | Sol Low |
| 특징의 수학적·물리적 타당성 검증 | Sol Low |
| FK 및 좌표계 검증, 특징 선택 전략 설계 | Sol Low |
| 특징과 성공·실패의 관계 분석 | Sol Low |

### 3.5 데이터 증강

| 작업 | 추천 모델 |
|---|---|
| 증강 설정값·비율·사용 여부 변경 | Luna Low |
| 증강 결과 개수 확인, 기존 실행 명령 작성 | Luna Low |
| 확정된 증강 알고리즘·보간 수식 구현 | Terra Low |
| 기존 증강 코드 수정 및 단위 테스트 | Terra Low |
| 새로운 증강·시계열 보간 방식 설계 | Sol Low |
| 속도·가속도 기반 증강 설계 | Sol Low |
| 라벨 보존 여부 및 물리적 타당성 검증 | Sol Low |
| 증강 전후 성능 차이 분석 | Sol Low |

### 3.6 머신러닝 및 모델 학습

| 작업 | 추천 모델 |
|---|---|
| 모델 설정값·목록 변경, 학습 명령 작성 | Luna Low |
| 기존 학습 결과 파일 확인 | Luna Low |
| 학습 코드 수정·오류 해결, 분류 모델 연결 | Terra Low |
| 확정된 모델 파이프라인 및 저장·로드 기능 구현 | Terra Low |
| 학습·하이퍼파라미터 탐색 전략 설계 | Sol Low |
| 모델 성능 개선 방향 및 통합·분리 모델 비교 | Sol Low |
| 새로운 모델 구조 및 성공·실패 판단 기준 설계 | Sol Low |
| Motion Quality 점수 설계 | Sol Low |

### 3.7 실험 평가 및 검증

| 작업 | 추천 모델 |
|---|---|
| 실험 결과·OOF 단순 집계 및 평가 지표 표 작성 | Luna Low |
| 기존 CV 실행 명령 작성 | Luna Low |
| Accuracy·F1-score·Confusion Matrix 계산 구현 | Terra Low |
| OOF 집계·평가 결과 저장·기존 CV 코드 수정 | Terra Low |
| 새로운 평가 방식 및 Nested CV 설계·검증 | Sol Low |
| 데이터 누수 및 특징 선택 편향 검증 | Sol Low |
| 모델별 성능 차이 및 통계적 신뢰성 분석 | Sol Low |
| 오분류 원인·Baseline 대비 성능 분석 | Sol Low |
| 후속 실험 설계 | Sol Low |

### 3.8 그래프 및 시각화

| 작업 | 추천 모델 |
|---|---|
| 기존 그래프 색상·제목·범례·축 이름 변경 | Luna Low |
| 크기·해상도·폰트·선 두께·레이아웃·형식 변경 | Luna Low |
| 새로운 그래프 및 실험 결과 비교 그래프 구현 | Terra Low |
| 특징 분포·Confusion Matrix 시각화 구현 | Terra Low |
| PCA·클러스터링 시각화 및 시각화 자동화 | Terra Low |
| 그래프 패턴·특징 분포·상관관계 분석 | Sol Low |
| PCA·클러스터링 결과 해석 및 특징 발굴 | Sol Low |

### 3.9 보고서 및 문서 작성

| 작업 | 추천 모델 |
|---|---|
| 보고서 오타·형식·레이아웃 수정, PDF 변환 | Luna Low |
| 확정된 실험 수치 및 기록 단순 정리 | Luna Low |
| 기존 보고서 통합, 실험 기록 자동화 | Terra Low |
| 실험 이력 보고서 및 기술 문서 작성 | Terra Low |
| 실험 결과 해석 및 모델 성능 비교 보고서 | Sol Low |
| 연구 방법의 타당성 및 실험 한계점 분석 | Sol Low |
| 후속 연구 방향 제안 및 최종 연구 보고서 작성 | Sol Low |

## 4. 실행 명령어

```bash
# 기본 실행 및 세션 관리
./cx
./cx "코드 수정하고 커밋 남겨줘"
./cx --new
./cx --resume
./cx --session SESSION_ID

# 프롬프트 및 템플릿
./cx -f prompts/current.md
./cx -t commit
./cx -t report

# 분류 및 실행 방식 제어
./cx --dry-run
./cx --no-planner --dry-run
./cx --no-planner
./cx --single
./cx --track
./cx --confirm

# 모델 직접 지정
./cx --profile economy   # Luna Low
./cx --profile balanced  # Terra Low
./cx --profile standard  # Sol Low
```

| 옵션 | 설명 |
|---|---|
| `--new` | 새로운 세션 시작 |
| `--resume` | 최근 프로젝트 세션 재개(기본값) |
| `--session` | 특정 세션 재개 |
| `--dry-run` | 분류 결과만 확인 |
| `--no-planner` | 기존 키워드 기반 라우팅 사용 |
| `--single` | Planner 및 작업 분리 없이 단일 모델 실행 |
| `--track` | 단일 작업도 상세 토큰 사용량 기록 |
| `--confirm` | 실행 전 사용자 확인 |
| `--profile` | 모델 직접 지정 및 자동 분류 생략 |

템플릿의 기본 프로필은 `commit: balanced`, `report: standard`, `advanced_report: advanced`입니다. 기존 세션이 없으면 `--new`를 사용합니다.

`./cx -t advanced_report`는 고급 보고서 템플릿을 사용합니다. 대기열에서도 `/advanced_report`로 같은 템플릿을 등록할 수 있습니다. 모델만 고정하려면 `--profile advanced` 또는 `/model advanced`를 사용합니다. `/model auto`는 자동 분류로 복귀합니다.

`고급 연구 보고서 작성해줘`처럼 명시한 요청은 CX가 직접 분류하고 템플릿 지침을 적용합니다. `고급 연구 보고서를 작성하고 커밋 남겨줘`는 `advanced`와 `balanced`를 순서대로 사용합니다. 모델을 직접 지정하면 해당 모델이 우선합니다.

## 5. 로컬 Planner 및 다중 모델 라우팅

```text
사용자 요청 → cx → codex_router.py
→ task_planner.py → Ollama / Qwen3 4B
→ JSON 작업 분류 → 검증·통합·호출 수 검사
→ Luna Low / Terra Low / Sol Low
→ 동일 세션 순차 실행
```

| 파일 | 역할 |
|---|---|
| `docs/codex/model-routing.md` | 사람용 모델 선택 기준 |
| `docs/codex/routing-policy.md` | AI 전용 분류 정책 |
| `.codex/routing.json` | 모델·Planner·Fallback 설정 |
| `.codex/config.toml` | Codex 기본 설정 |
| `scripts/task_planner.py` | 로컬 LLM 호출 및 응답 검증 |
| `scripts/explicit_routing.py` | 명시적 Task Routing 검증 및 병합 |
| `scripts/codex_router.py` | 작업 통합·실행·세션 관리 |
| `AGENTS.md`, `docs/agent/` | 실제 작업 실행 규칙 |

- Planner는 현재 요청과 분류 정책만 읽으며 직접 작업을 실행하지 않습니다.
- Planner 설정은 `routing.json`을 기준으로 합니다.
- Qwen이 분류한 연속 동일 Profile 작업은 설정에 따라 통합합니다. 자동 분류 계획이 호출 제한을 초과하면 원본 요청을 단일 모델로 처리합니다.
- 템플릿, `--profile`, `--single`, `--no-planner` 사용 시 Planner를 생략합니다.
- 단일 작업은 대화형, 다중 작업과 `--track`은 비대화형으로 실행합니다.
- 다중 작업 실행 중 실패 또는 완료 미확인 시 후속 작업을 중단합니다.

자동 모드에서 Markdown `Task Routing` 제목 아래에 번호, Profile, 작업 범위를 적으면 Qwen이 번호별로 분류합니다. CX는 분류 결과의 개수와 Profile 순서를 원문과 대조한 뒤 사용자 지정 병합 규칙을 적용합니다. `## 1. Task Routing`처럼 제목에 번호를 붙여도 됩니다.

```markdown
## Task Routing

- Task 1 (standard): 실험 설계
- Task 2 (balanced): 코드 구현 및 테스트
- Task 3 (economy): 실험 실행
- Task 4 (economy): 결과 집계

Task 3과 Task 4는 병합할 수 있다.
```

연속된 동일 Profile의 두 Task는 해당 번호로 병합을 허용하고 `task_routing.merge_same_profile`이 켜져 있을 때만 한 번에 호출합니다. 예제는 3회 호출합니다. 허용 문장을 생략하거나 대신 `병합 금지` 또는 `Task 3과 Task 4는 병합할 수 없다.`라고 쓰면 4회 호출합니다.

번호는 1부터 실행 순서대로 적고 작업 범위는 각 Task 행에 적습니다. 각 호출에는 원 요청 전문과 해당 단계의 사용자 작성 작업 범위를 전달합니다. 따라서 명시적 분류가 유효하면 공통 제한 문구가 있어도 지정한 순서를 유지합니다. Qwen 장애나 분류 불일치 시 해당 계획의 실행을 중단합니다. 잘못된 번호, 미등록 Profile, 모순된 병합 지시, 호출 한도 초과는 라우팅 오류로 처리합니다. 템플릿과 직접 지정한 `--profile`이 우선하며, 명시적 Task가 여러 개면 `--single`과 함께 사용할 수 없습니다. `--dry-run`으로 호출 순서와 범위를 확인할 수 있습니다.

## 6. Ollama 설치 및 실행

Ollama는 전역 설치하고 모델은 프로젝트 내부 `.ollama/models/`에 저장합니다.

```bash
# 최초 설치
brew install ollama
chmod +x start_ollama

# 터미널 1: 프로젝트 전용 서버 실행
./start_ollama

# 터미널 2: 최초 모델 다운로드
ollama pull qwen3:4b

# 모델 및 저장 위치 확인
ollama list
du -sh .ollama/models

# 분류 확인 및 실행
./cx --dry-run
./cx
```

서버 종료는 `Ctrl + C`를 사용하며, 전역 쉘 설정은 변경하지 않습니다.

`.gitignore`에 `/.ollama/`, `/outputs/codex/`, 개인 프롬프트 및 가상환경을 제외합니다. 공통 템플릿·라우터·정책·설정 파일은 민감정보가 없는 경우 Git으로 관리합니다.

## 7. 사용량 기록 및 주의사항

| 파일 | 기록 내용 |
|---|---|
| `outputs/codex/usage_history.csv` | 모델·토큰·캐시·실행 시간·상태 |
| `outputs/codex/planner_history.csv` | 모델 로딩·추론 시간·토큰·작업 개수 |

두 기록은 `run_id`를 통해 연결할 수 있습니다.

`outputs/codex/routing_history.csv`에는 최종 라우팅 계획의 분류 방식, 원래 작업 수,
병합 후 작업 수, 계획된 호출 수, 프로필과 결정 사유를 기록합니다. 사전 분석의 사용·폐기와
재시도도 같은 파일에 별도 이벤트로 기록합니다. 이 파일의 호출 수는 실행 전 계획이며,
실제 실행 내역은 `usage_history.csv`와 `run_id`로 대조합니다.

Codex JSON의 `turn.completed.usage`는 세션 누적값입니다. CX는 실행마다 고유 참조를
프롬프트에 붙여 로컬 JSONL의 해당 턴을 찾습니다. 응답 ID로 중복을 제거하고, 응답별 합계와
로그의 턴 누계가 일치할 때만 개별 사용량을 기록합니다. 기존 CSV는 같은 헤더를 유지하며
`usage_source`에 집계 방식 또는 미제공 사유를 남깁니다. 로그 누락이나 버전별 형식 차이로
귀속을 검증할 수 없는 경우 토큰 열은 비워 둡니다.


```bash
# 기록 확인
tail -n 10 outputs/codex/usage_history.csv
tail -n 10 outputs/codex/planner_history.csv

# 사용량 비교
./cx --track
./cx --single --track
./cx --profile standard --track
```

- 로컬 Planner는 Codex 사용량을 소모하지 않습니다.
- 동일 세션 유지가 캐시 재사용을 보장하지 않습니다.
- 토큰 사용량과 Codex 구독 사용량 제한은 동일한 지표가 아닙니다.
- 단일 대화형 실행의 상세 토큰 기록에는 `--track`을 사용합니다.
- `--dry-run`은 Codex를 실행하거나 CSV를 저장하지 않습니다.
- Planner와 키워드 분류 결과는 서로 다를 수 있습니다.
- 현재 키워드 규칙에서 일반 커밋은 Luna Low로 분류될 수 있으나 안전한 커밋은 Terra Low를 권장합니다.
- 모델의 완료 보고는 실제 작업의 정확성을 보장하지 않습니다.
- 민감정보 검사와 Git 추적 해제만으로 완전한 보안을 보장하지 않습니다.
- 명시적으로 요청하지 않은 학습·CV·Test·전체 특징 재계산·증강 실행은 제한합니다.
- 실제 분류 정확도와 사용량 절감 효과는 실행 기록으로 검증합니다.
- 모델 ID와 CLI 지원 여부는 실제 설치 환경에서 확인합니다.
