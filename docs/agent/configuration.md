# 실험 설정 관리

## 설정 파일
- 일상적인 실험 선택은 experiment.local.json에서 관리합니다.
- 공유 템플릿은 experiment.example.json입니다.
- Python 상수에 개인 실험 선택을 넣지 않습니다.
- local은 Git 제외 상태를 유지합니다.
- 공유 example에 개인 실험 선택을 복사하지 않습니다.

## 값 보존
- 기존 local의 모델·특징·후보·파라미터·보정값을 보존합니다.
- example의 빈 목록이나 예시값으로 local을 초기화하지 않습니다.
- 이름만 변경하는 요청에서는 특징과 파라미터를 보존합니다.
- 모델·특징이 미선택이면 누락 항목을 안내하고 종료합니다.
- 선택이 필요한 새 축·임계값은 null 등 기존 미선택 표현을 사용합니다.
- 사용자가 추천·설정을 요청하면 근거와 예시값/검증값 여부를 설명합니다.

## 공통 항목과 순서
- example에 공통 항목을 추가하면 존재하는 local에도 추가합니다.
- data1/data2의 example과 존재하는 local에 공통 항목을 함께 반영합니다.
- 데이터셋별 기존 값은 덮어쓰지 않습니다.
- 최상위와 공통 객체의 키 순서를 맞춥니다.
- feature_config는 FeatureConfig 필드 순서를 따릅니다.
- JSON 파싱, 키 순서, 기존 local 값 보존을 확인합니다.

## 후보 선택
- 단독 model·feature_names, batch, nested_cv의 선택은 독립적으로 관리합니다.
- 단독 선택이 비어 있어도 batch 후보가 완비되면 batch가 실행되어야 합니다.
- 비교는 특징 N그룹 × 모델 설정 M개로 구성합니다.
- 같은 모델의 다른 파라미터는 별도 이름의 후보로 등록할 수 있어야 합니다.
- 그룹 이름은 실제 특징 내용과 개수를 표현합니다.
- both 확장 후 실제 입력 열 수도 확인합니다.
- 그룹별 증강 사용 여부와 공통 증강 상세 설정의 역할을 보존합니다.

## 적용 파일과 데이터셋별 경로

- ALICE_EXPERIMENT_CONFIG와 실행 인자를 확인해 실제 적용 설정을 식별합니다.
- 파일 이름만으로 기본 설정과 자동 병합된다고 가정하지 않습니다.
- 데이터셋별 설정·분할·결과 경로를 구분합니다.

| 구분 | 개인 설정 | 분할 경로 |
|---|---|---|
| data1 | experiment.data1.local.json | data/splits_data1/ |
| data1_sim | experiment.data1_sim.local.json | data/splits_data1_sim/ |
| data2 | experiment.data2.local.json | data/splits_data2/ |
| combined | experiment.combined.local.json | data/splits_combined/ |

### 공통 설정과 공유 템플릿
- experiment.local.json과 experiment.example.json도 존재합니다.
- 두 파일이 기본 설정인지, 공통 설정인지, 별도 실험 설정인지는
  실제 설정 로딩 코드에서 확인합니다.
- 데이터셋별 local과 자동으로 병합되거나 상속된다고 가정하지 않습니다.
- 공유 템플릿은 실제로 존재하는 example 파일을 확인해 갱신합니다.
- example에 공통 항목을 추가하면 해당 항목을 사용하는 기존 local에도
  추가하되 기존 값을 덮어쓰지 않습니다.
- local 파일은 Git 제외 상태를 유지합니다.

### 데이터와 결과 관리
- 각 설정이 사용하는 raw 데이터, 분할 manifest, 결과 저장 경로를 확인합니다.
- 결과 경로는 실제 적용 설정을 따르며 이름만 보고 추정하지 않습니다.
- data1_sim의 변환 범위와 원본 데이터 관계는 코드와 문서로 확인합니다.
- 원본과 변환본·증강본이 학습과 검증에 나뉘어 들어가지 않도록 합니다.
- combined에서는 dataset과 episode_id를 함께 사용해 에피소드를 식별합니다.
- 기존 Test의 원본과 변환본도 후보 선택용 학습·검증에 포함하지 않습니다.
- 데이터셋 간 관절 매핑·엄지 대응·단위·보정값을 검증 없이 복사하지 않습니다.
- 공통 항목을 추가할 때 데이터셋별 모델·특징·파라미터·보정값을 보존합니다.