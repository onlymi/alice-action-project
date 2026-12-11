# Codex 작업별 모델 선택 기준

## 1. 기본 운영 원칙

- Codex 사용량 절감과 연구 코드의 정확성 유지를 목표로 합니다.
- 모든 모델의 Reasoning Effort는 `low`로 유지합니다.
- 명확한 절차에 따른 실행은 Luna, 기존 코드 이해 및 구현은 Terra, 연구 설계·분석·검증은 Sol을 사용합니다.
- 복합 요청은 Sol → Terra → Luna 순서로 우선 선택합니다.
- 분류되지 않은 요청은 Sol Low를 사용합니다.
- 모델 선택과 실제 작업 실행 권한은 별개입니다. 학습, CV, Test, 전체 특징 재계산 및 증강 실행은 기존 AGENTS.md 규칙을 준수합니다.

## 2. 모델 프로필

| 프로필 | 모델 ID | 추론 강도 | 주요 역할 |
|---|---|---|---|
| `economy` | `gpt-6-luna` | Low | 단순 실행 및 가공 |
| `balanced` | `gpt-6.1-terra` | Low | 기존 기능 수정 및 구현 |
| `standard` | `gpt-6.2-sol` | Low | 설계, 분석 및 검증 |

## 3. Git 및 프로젝트 관리

| 작업 | 추천 모델 |
|---|---|
| Git 커밋 및 커밋 메시지 작성 | Luna Low |
| Git Push 및 상태 확인 | Luna Low |
| 변경사항 검토 및 관련 변경사항별 커밋 분리 | Luna Low |
| 개인정보 및 인증 정보 기본 검사 | Luna Low |
| 불필요한 파일 확인 | Luna Low |
| `.gitignore` 수정 및 Git 추적 해제 | Luna Low |
| 파일명·경로 변경, 파일 복사 및 이동 | Luna Low |
| Git 충돌 해결 | Terra Low |
| 프로젝트 폴더 구조 변경 | Terra Low |
| 프로젝트 전체 구조 재설계 | Sol Low |
| 복잡한 보안 문제 및 취약점 분석 | Sol Low |

## 4. 설정 및 Agent Harness

| 작업 | 추천 모델 |
|---|---|
| JSON 설정값 및 하이퍼파라미터 값 변경 | Luna Low |
| 설정 파일 복제 | Luna Low |
| Markdown 오타 수정 및 README 형식 수정 | Luna Low |
| 단순 프롬프트 템플릿 작성·수정 | Luna Low |
| `routing.json` 키워드 추가 | Luna Low |
| 새로운 설정 항목 추가 및 설정 로더 수정 | Terra Low |
| `requirements.txt`, `pyproject.toml` 관리 | Terra Low |
| 라우터 기능 구현 및 수정 | Terra Low |
| AGENTS.md 내용 정리 및 Agent 문서 중복 제거 | Terra Low |
| AGENTS.md 규칙 설계 및 검증 | Sol Low |
| Agent Harness 전체 설계 | Sol Low |

## 5. 데이터 처리

| 작업 | 추천 모델 |
|---|---|
| CSV 파일 개수 확인 및 단순 집계 | Luna Low |
| CSV 열 이름 변경 및 형식 변환 | Luna Low |
| 데이터 파일 목록 정리 | Luna Low |
| 기존 데이터 분할 스크립트 실행 | Luna Low |
| 데이터셋 기초 통계 계산 | Terra Low |
| 데이터 전처리·검증 코드 구현 | Terra Low |
| 기존 데이터 분할 코드 수정 | Terra Low |
| 확정된 Working Hand 판별 규칙 구현 | Terra Low |
| 새로운 데이터 분할 방식 설계 | Sol Low |
| Working Hand 판별 방법 설계 | Sol Low |
| Real/Sim 통합 방법 설계 | Sol Low |
| 데이터 분포 차이 분석 | Sol Low |
| 데이터 누수 검증 | Sol Low |

## 6. 특징 추출

| 작업 | 추천 모델 |
|---|---|
| 특징 이름·목록·설정값 변경 | Luna Low |
| 기존 특징 추출 함수 호출 | Luna Low |
| 확정된 수식의 특징 구현 | Terra Low |
| 기존 특징 계산식 수정 | Terra Low |
| 특징 추출 코드 리팩토링 및 오류 수정 | Terra Low |
| 특징 단위 테스트 작성 | Terra Low |
| 새로운 특징 설계 및 발굴 | Sol Low |
| 특징의 물리적 타당성 검토 | Sol Low |
| 특징 계산식의 수학적 검증 | Sol Low |
| FK 및 좌표계 검증 | Sol Low |
| 특징 선택 전략 설계 | Sol Low |
| 특징과 성공·실패의 관계 분석 | Sol Low |

## 7. 데이터 증강

| 작업 | 추천 모델 |
|---|---|
| 증강 설정값·비율·사용 여부 변경 | Luna Low |
| 증강 결과 개수 확인 | Luna Low |
| 기존 증강 실행 명령 작성 | Luna Low |
| 확정된 증강 알고리즘 구현 | Terra Low |
| 기존 증강 코드 수정 | Terra Low |
| 증강 단위 테스트 작성 | Terra Low |
| 확정된 보간 수식 구현 | Terra Low |
| 새로운 증강 방법 설계 | Sol Low |
| 시계열 보간 방식 설계 | Sol Low |
| 속도·가속도 기반 증강 설계 | Sol Low |
| 증강의 라벨 보존 여부 검증 | Sol Low |
| 증강의 물리적 타당성 검토 | Sol Low |
| 증강 전후 성능 차이 분석 | Sol Low |

## 8. 머신러닝 및 모델 학습

| 작업 | 추천 모델 |
|---|---|
| 기존 모델 설정값 및 학습 모델 목록 변경 | Luna Low |
| 학습 실행 명령어 작성 | Luna Low |
| 학습 결과 파일 확인 | Luna Low |
| 기존 모델 학습 코드 수정 및 오류 수정 | Terra Low |
| 새로운 분류 모델 연결 | Terra Low |
| 확정된 모델 파이프라인 구현 | Terra Low |
| 모델 저장 및 로드 기능 구현 | Terra Low |
| 하이퍼파라미터 탐색 전략 설계 | Sol Low |
| 모델 학습 전략 설계 | Sol Low |
| 모델 성능 개선 방향 분석 | Sol Low |
| 통합 모델과 분리 모델 비교 | Sol Low |
| 새로운 모델 구조 설계 | Sol Low |
| 성공·실패 판단 기준 설계 | Sol Low |
| Motion Quality 점수 설계 | Sol Low |

## 9. 실험 평가 및 검증

| 작업 | 추천 모델 |
|---|---|
| 기존 실험 결과 확인 및 단순 집계 | Luna Low |
| 기존 CV 실행 명령어 작성 | Luna Low |
| 저장된 OOF 결과 단순 집계 | Luna Low |
| 저장된 평가 지표 표 작성 | Luna Low |
| Accuracy, F1-score 계산 코드 구현 | Terra Low |
| Confusion Matrix 계산 코드 구현 | Terra Low |
| OOF 결과 집계 코드 구현 | Terra Low |
| 기존 CV 코드 수정 | Terra Low |
| 평가 결과 저장 기능 구현 | Terra Low |
| 새로운 평가 방식 설계 | Sol Low |
| Nested CV 설계 및 구현 | Sol Low |
| 데이터 누수 및 특징 선택 편향 검증 | Sol Low |
| 모델별 성능 차이 해석 | Sol Low |
| 실험 결과의 통계적 신뢰성 검토 | Sol Low |
| 잘못 분류된 에피소드 원인 분석 | Sol Low |
| Baseline 대비 성능 분석 | Sol Low |
| 후속 실험 설계 | Sol Low |

## 10. 그래프 및 시각화

| 작업 | 추천 모델 |
|---|---|
| 기존 그래프 색상·제목·범례·축 이름 변경 | Luna Low |
| 그래프 크기·해상도·폰트·선 두께 변경 | Luna Low |
| 기존 그래프 레이아웃 및 저장 형식 수정 | Luna Low |
| 새로운 그래프 코드 구현 | Terra Low |
| 실험 결과 비교 그래프 구현 | Terra Low |
| 특징 분포 시각화 구현 | Terra Low |
| Confusion Matrix 시각화 구현 | Terra Low |
| PCA 및 클러스터링 시각화 구현 | Terra Low |
| 여러 실험의 시각화 자동화 | Terra Low |
| 그래프에서 나타나는 패턴 분석 | Sol Low |
| 특징 분포 및 상관관계 해석 | Sol Low |
| PCA 및 클러스터링 결과 해석 | Sol Low |
| 시각화를 통한 새로운 특징 발견 | Sol Low |

## 11. 보고서 및 문서 작성

| 작업 | 추천 모델 |
|---|---|
| 보고서 오타·형식·레이아웃 수정 | Luna Low |
| 보고서 PDF 변환 | Luna Low |
| 확정된 실험 수치를 표로 정리 | Luna Low |
| 실험 기록 단순 정리 | Luna Low |
| 기존 보고서 통합 | Terra Low |
| 실험 기록 자동화 기능 구현 | Terra Low |
| 실험 이력 보고서 작성 | Terra Low |
| 코드 사용법 및 기술 문서 작성 | Terra Low |
| 실험 결과 해석이 포함된 보고서 | Sol Low |
| 모델 성능 비교 분석 보고서 | Sol Low |
| 실험 한계점 분석 | Sol Low |
| 연구 방법의 타당성 평가 | Sol Low |
| 후속 연구 방향 제안 | Sol Low |
| 최종 연구 보고서 작성 | Sol Low |

## 12. 작업 목적별 비교

| 작업 대상 | Luna Low | Terra Low | Sol Low |
|---|---|---|---|
| 특징 | 설정값 변경 | 수식 구현 | 수식 설계·검증 |
| 증강 | 증강 비율 변경 | 알고리즘 구현 | 알고리즘 설계·검증 |
| 모델 | 설정 변경 | 모델 연결 | 학습 전략 설계 |
| 평가 | 결과 집계 | 평가 코드 구현 | 평가 타당성 검증 |
| 그래프 | 디자인 수정 | 그래프 구현 | 그래프 해석 |
| 보고서 | 형식 수정 | 결과 문서화 | 연구적 분석 |
| Git | 안전한 커밋 | 충돌 해결 | 복잡한 보안 문제 분석 |
| Agent | 오타 수정 | 문서 정리 | 하네스 설계 |

## 13. 실행 예시

```bash
# 자동 라우팅
./cx
./cx "커밋 남겨줘"
./cx -f prompts/templates/commit.md
./cx -f prompts/templates/report.md

# 분류만 확인
./cx --dry-run -f prompts/templates/commit.md
./cx --dry-run -f prompts/templates/report.md

# 모델 직접 지정
./cx --profile economy -f prompts/templates/commit.md
./cx --profile balanced "확정된 특징 수식을 구현해줘"
./cx --profile standard -f prompts/templates/report.md
```

## 14. 라우팅 관리 및 주의사항

- `.codex/routing.json`은 실제 자동 분류 규칙이며, 이 문서는 모델 선택 기준을 설명하는 참고 문서입니다.
- `AGENTS.md`와 `docs/agent/`의 작업 규칙은 모델과 관계없이 적용합니다.
- 키워드 분류는 문맥을 완전히 이해하지 못합니다. 제한사항에 포함된 단어 때문에 높은 모델이 선택될 수 있습니다.
- 작업 내용과 제한사항의 분리 처리를 라우터에 구현한 경우, 제한사항은 분류에서만 제외하고 전체 프롬프트는 Codex에 전달합니다.
- 안전한 커밋의 개인정보·인증 정보 검사는 완전성을 보장하지 않습니다. 필요한 경우 Gitleaks 등 전용 검사 도구를 병행하며, 과거 커밋의 민감 정보는 추적 해제만으로 제거되지 않습니다.
- 모델별 분류는 작업 난이도에 따른 권장안이며 실제 성능 및 Codex 사용량 측정 결과가 아닙니다.
- 모델 ID와 CLI 지원 여부는 현재 계정 및 설치 환경에서 확인합니다.
- 현재 외부 라우터는 세션 시작 시 모델을 선택하며, 세션 중 자동 모델 전환은 수행하지 않습니다.
