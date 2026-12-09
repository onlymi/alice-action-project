# 문서 안내

처음에는 **실험 가이드 → 데이터별 준비 → 특징 선택 → 결과 시각화** 순서로 읽으면 됩니다. 사용법은 아래 네 문서에서 관리하고, 보정 근거와 날짜가 있는 실험 기록은 별도로 보관합니다. 문서의 설정 예시는 현재 local 값이나 최적 파라미터가 아닙니다.

## 실행할 때 읽는 문서

| 순서 | 문서 | 읽고 할 수 있는 일 |
|---|---|---|
| 1 | [실험 설정부터 최종 평가까지](experiment_guide.md) | 설정 파일·데이터셋 선택, 단독 CV, batch, nested CV, 증강 비교, 결과 해석, 최종 학습·저장 모델 평가 |
| 2 | [data2 준비·보정·실험](data2_guide.md) | data1과의 차이, 라벨 기준, 컬럼 매핑, 분할, 3·4·6번 보정값, URDF 검사와 남은 확인 |
| 3 | [특징 선택과 계산 기준](feature_guide.md) | 개방 전·중·후 관찰 구간, 관절 각속력과 공간 속력, 위치·가속도·엄지 특징 선택 |
| 4 | [시각화와 오분류 해석](visualization_guide.md) | OOF 입력 선택, 모든 특징 쌍 PDF, 오류 에피소드 ID, K-means 군집·PCA 해석 |

일반 데이터 보관 구조는 [data 안내](../data/README.md), 전체 구현 구조는 [src 안내](../src/README.md)에 있습니다. 상세 계산식과 모델·증강 API는 해당 패키지 문서를 기준으로 확인합니다.

| 상세 내용 | 문서 |
|---|---|
| 전체 특징 정의·필수 설정·단위·경계 처리 | [features](../src/features/README.md) |
| 모델 이름·지원 파라미터·L1/L2/Elastic Net | [models](../src/models/README.md) |
| smooth/jittering·Train 전용 증강·시계열 저장 | [augmentation](../src/augmentation/README.md) |
| URDF 관절·CSV 대응·범위 검사 | [robot](../src/robot/README.md) |
| 분할 생성과 덮어쓰기 보호 | [dataset_split](../src/dataset_split/README.md) |

## 보정과 실패 원인을 조사할 때

[data1 에피소드 1 보정 근거](analysis/data1_calibration.md)는 영상과 CSV에서 닫힘·열림 기준을 정한 뒤 손바닥 기울기와 재이동 기준으로 확장한 기록입니다. 수치 원본은 [관절 보정 CSV](analysis/episode_000001_state_calibration.csv)에 있습니다. data2의 보정과 URDF 점검은 별도 파일을 찾지 않고 [data2 가이드](data2_guide.md)에서 이어 읽을 수 있습니다.

[반복 실패 진단](analysis/failure_diagnosis.md)은 특정 RBF SVM·3-NN 실행에서 놓친 실패를 기준으로, 설정 확인 → 개방 구간·영상 대조 → 손가락 시계열 → OOF 변화표 순서로 조사한 기록입니다. 완료 여부와 수치는 그 기록의 대상 실행에만 해당하며, 현재 local의 상태를 대신하지 않습니다.

## 날짜가 있는 과거 기록

과거 수치와 구현 변경 근거는 최신 사용법과 섞지 않고 `archive/`에 보존합니다. 아래의 최고점·미실험 목록은 **각 확인 날짜 기준**입니다. 이후 결과를 자동 반영하지 않으며 data2나 Test·중첩 OOF와 합쳐 순위를 만들지 않습니다.

| 날짜 | 보관 문서 | 범위 |
|---|---|---|
| 2026-11-24 | [초기 LDA 실험](archive/lda_results_20261124.md) | 당시 custom 8개 실행의 특징·OOF·혼동행렬 |
| 2026-11-29 | [특징 실험 현황](archive/feature_results_20261129.md) | 당시 511개 OOF 기록의 개선·제한적 효과·미평가 특징 |
| 2026-12-02 | [특징 계산 검수](archive/feature_audit_20261202.md) | 부호 해석, 단계 평활화·각속력 수정, 추출 범위와 재실행 영향 |

원본 실험 결과는 data1 `outputs/data1/baseline/`, data2 `outputs/data2/baseline/`, PDF는 `outputs/reports/날짜_시간/`에 있습니다. outputs는 Git 제외이므로 다른 환경에 없을 수 있습니다. 보관 문서가 참조하는 원본이 없을 때는 해당 경로를 기록으로 남기고 파일이 없음을 표시합니다.
