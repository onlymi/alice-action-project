# 실험 설정 관리

## 설정 선택·보존
- ALICE_EXPERIMENT_CONFIG, 실행 인자, 로딩 코드로 실제 적용 파일·병합 여부를 확인합니다. 파일명만으로 상속/병합을 가정하지 않습니다.
- 개인 선택은 데이터셋별 local에만 저장하고 Git 제외를 유지합니다. Python 상수나 공유 example에 복사하지 않습니다.
- 기존 모델·특징·후보·파라미터·보정값을 보존합니다. example의 빈 목록/예시값으로 초기화하지 않으며 이름만 변경할 때도 내용은 유지합니다.
- 모델·특징 미선택 시 누락을 안내하고 종료합니다. 새 축·임계값은 null 등 기존 미선택 표현을 사용합니다. 추천/설정 요청 시 근거와 예시값/검증값 여부를 설명합니다.

## 공통 항목
- 실제 존재하는 공유 example과 해당 항목을 사용하는 기존 local(data1/data2 포함)에 공통 항목을 추가하되 기존 값을 덮어쓰지 않습니다.
- 최상위·공통 객체 키 순서를 맞추고 feature_config는 FeatureConfig 필드 순서를 따릅니다. JSON 파싱·키 순서·local 값 보존을 확인합니다.

## 후보
- 단독 model/feature_names, batch, nested_cv 선택은 독립적입니다. 단독 선택이 비어도 완비된 batch는 실행 가능해야 합니다.
- 특징 N그룹 × 모델 설정 M개 비교; 동일 모델의 다른 파라미터는 별도 이름으로 등록 가능해야 합니다.
- 그룹명은 실제 특징 내용·개수를 표현하고 both 확장 후 입력 열 수를 확인합니다. 그룹별 증강 여부와 공통 상세 설정의 역할을 보존합니다.

## 경로
| 데이터셋 | 개인 설정 | 분할 |
|---|---|---|
| data1 | experiment.data1.local.json | data/splits_data1/ |
| data1_sim | experiment.data1_sim.local.json | data/splits_data1_sim/ |
| data2 | experiment.data2.local.json | data/splits_data2/ |
| combined | experiment.combined.local.json | data/splits_combined/ |

- experiment.local.json / experiment.example.json의 역할도 로딩 코드로 확인합니다.
- raw·manifest·결과 경로는 실제 적용 설정에서 확인합니다. data1_sim 변환 범위와 원본 관계는 코드·문서로 확인합니다.
- 데이터셋 간 관절 매핑·엄지 대응·단위·보정값을 검증 없이 복사하지 않습니다.
- 분할 시 원본/변환본/증강본 누수 및 combined 식별 규칙은 evaluation.md를 따릅니다.