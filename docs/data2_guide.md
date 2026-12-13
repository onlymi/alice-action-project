# data2 준비·보정·실험 가이드

data2는 기존 물병 데이터의 추가 에피소드가 아니라, 시뮬레이션의 오른손 블록 놓기 데이터입니다. 계산 코드는 공유하되 원본·설정·보정·분할·결과를 분리해 사용합니다. 이 문서는 2026-12-04의 데이터 비교와 2026-12-06의 경로 정리·초기 보정·URDF 범위 점검을 연결한 안내입니다. 개인 local 값은 바뀔 수 있으므로 실제 실행에서는 저장된 설정을 확인하세요.

## 1. 작업과 정답 라벨 이해

대표 영상에서 data1은 실제 로봇 왼손으로 물병을 노란 상자에 놓고, data2는 시뮬레이션 오른손으로 빨간 블록을 회색 트레이에 놓습니다. 모든 에피소드의 동작을 영상으로 전수 검수한 것은 아닙니다.

제공된 data2 실패 기준은 **물체를 상자 안에 놓은 뒤 크게 회전하거나 기울어지는 경우**이며, **떨어지는 도중의 큰 회전·기울어짐도 포함**합니다. 상자에 들어갔다는 사실만으로 성공으로 보지 않습니다. 제공자가 영상을 보고 라벨을 부여했으므로 일부 사례는 모호할 수 있고, ‘크게’의 수치 각도·지속 시간은 제공되지 않았습니다.

코드는 `fail/`을 0, `success/`를 1로 읽습니다. 영상을 자동 재판정하거나 라벨을 바꾸지 않습니다. 현재 특징은 로봇 관절과 FK를 사용하며 물체 자체의 기울기를 직접 측정하지 않습니다. OOF 오분류를 조사할 때 원본 영상과 대조하되, 예측과 다르다는 이유만으로 정답을 바꾸지 않습니다.

## 2. 원본과 분할 보관

```text
data/
├── raw/
│   ├── data1/
│   │   ├── fail/
│   │   ├── success/
│   │   └── video/           # 기존 영상 배치 유지
│   └── data2/
│       ├── fail/
│       ├── success/
│       └── video/
│           ├── fail/
│           └── success/
├── splits/                 # data1 분할
└── splits_data2/           # data2 분할
```

| 항목 | data1 | data2 |
|---|---:|---:|
| 전체 CSV / 영상 | 48 / 48 | 43 / 43 |
| 성공 / 실패 | 27 / 21 | 17 / 26 |
| 실패 비율 | 43.75% | 약 60.47% |
| Development | 성공 23 + 실패 17 = 40 | 성공 13 + 실패 22 = 35 |
| 고정 Test | 성공 4 + 실패 4 = 8 | 성공 4 + 실패 4 = 8 |
| 5-fold Train / Valid | 32 / 8 | 28 / 7 |

data2는 seed 42로 별도 분할이 생성되어 있습니다. Fold 1~3의 Valid는 성공 3·실패 4, Fold 4~5는 성공 2·실패 5입니다. 기존 data1 분할 구성은 보존했고 경로와 데이터셋 ID만 갱신했습니다.

data2 번호는 3~55 사이 43개로 연속적이지 않으며 **1·2번은 없습니다.** data1과 겹치는 번호는 37개지만 같은 동작 ID가 아닙니다. 그중 23개는 라벨 폴더도 다르며 두 데이터셋 사이 동일 SHA-256 CSV는 없었습니다. `data2/success/episode_000003.csv`처럼 데이터셋까지 포함해 식별합니다. 빠진 번호의 이유는 제공 파일만으로 알 수 없습니다.

원본은 Git 제외이고 분할 목록은 추적합니다. 새 환경에서 원본을 별도로 준비해야 합니다. 프로젝트 로더는 기존 결과에 저장된 옛 원본 경로를 새 위치로 해석하며 과거 결과 파일을 덮어쓰지 않습니다. 전체 배치는 [데이터 구조](../data/README.md)를 참고하세요.

## 3. 입력 형식과 시간 해상도 확인

두 데이터 모두 메타데이터 5개와 state/action 관절값 52개, 총 57컬럼이지만 이름과 순서가 다릅니다. 각 데이터셋 내부에서는 컬럼 순서가 같습니다.

| 항목 | data1 | data2 |
|---|---:|---:|
| 전체 CSV 행 수 | 16,236 | 8,343 |
| 행 수 최소 / 중앙값 / 최대 | 266 / 326 / 516 | 158 / 184 / 352 |
| 기록 길이 최소 / 중앙값 / 최대 | 8.83 / 10.83 / 17.17초 | 16.86 / 19.66 / 37.70초 |
| timestamp 간격 | 약 0.03333초 | 약 0.10604~0.10741초 |
| 기록 주기 | 약 30Hz | 약 9.31~9.43Hz |

길이는 마지막 timestamp에서 첫 값을 뺀 것입니다. 검사한 양쪽 CSV에서 NaN·무한대·timestamp 중복·역행은 없었고 모두 0초부터 시작했습니다. data2 CSV와 영상은 클래스·파일명으로 일대일 대응하고 영상 프레임 수와 CSV 행 수가 일치합니다. 영상은 640×360, 9.31fps 25개·9.43fps 16개·9.37fps 2개이며 대표 data1 영상은 30fps입니다. 행/프레임 수 일치만으로 별도 동기화 신호까지 검증한 것은 아닙니다.

속도·가속도는 실제 timestamp로 계산합니다. data2를 30Hz로 간주하지 않습니다. 0.1초는 약 한 기록 간격이므로 짧은 최대 속력·각도 변화·손가락 시차의 해상도가 낮습니다. 보간해도 기록 사이의 급격한 움직임을 복원하지는 못합니다.

자동 단계 검출의 7샘플 평활화는 명목 길이가 data1 약 0.23초에서 data2 약 0.75초가 됩니다. 중심 양끝은 6개 간격이므로 약 0.20초·0.64초입니다. 샘플 수 기반 유지 조건도 있어 같은 코드가 같은 의미의 단계를 잡는지 별도 대조해야 합니다.

### 컬럼 대응과 단위

로더의 `column_mapping`은 공통 이름에서 원본 CSV 이름으로 대응합니다. 메모리에서 이름만 맞추며 원본을 재저장하지 않습니다.

| 공통 이름 | data2 원본 이름 |
|---|---|
| `state.r_sh_p` | `observation.state.r_sh_p` |
| `state.l_sh_p` | `observation.state.l_sh_p` |
| `state.r_hand_index` | `observation.state.right_index` |
| `state.l_hand_index` | `observation.state.left_index` |
| `action.r_hand_index` | `action.right_index` |
| `action.l_hand_index` | `action.left_index` |

팔 action 이름 `action.r_sh_p` 등은 그대로이고 메타데이터 `episode_index`, `frame_index`, `index`, `task_index`, `timestamp`도 공통입니다. `task_index=0`이 같아도 작업·라벨 의미가 같다는 뜻은 아닙니다.

현재 data1 변환본·data2·통합 실험은 [공통 매핑](../config/sim_column_mapping.json)을 사용합니다. 좌우 26관절의 state/action 52컬럼을 대응하며, 아래의 data2 이름은 source 접두사(`observation.state.` 또는 `action.`)를 생략했습니다.

| data1 공통 관절명 | data2 채널 | 참고 해석 |
|---|---|---|
| `l_hand_thumb_p` | `left_thumb` | pitch, 굽힘 |
| `l_hand_thumb_y` | `left_thumb_aux` | yaw, 회전 |
| `r_hand_thumb_p` | `right_thumb` | pitch, 굽힘 |
| `r_hand_thumb_y` | `right_thumb_aux` | yaw, 회전 |

이 대응은 이름 관례와 기록에서 관측된 움직임에 근거한 참고 해석입니다. 메타데이터에는 p·y·aux의 물리적 의미가 정의되어 있지 않아 `finger_mapping_confirmed=false`를 유지합니다.

새 오른손 state 최댓값은 검지 약 1.0981, 중지 1.0999, 약지 1.0984, 소지 1.1010으로 기존 왼손 약 1.5708과 다릅니다. 새 검지 action 최댓값은 약 1.5708입니다. 이 차이를 단순 보정 배율이나 실제 추종 오차라고 확정하지 않습니다. state는 소수점 네 자리이며 음수 기록도 있어 차분 정밀도와 스케일·단위·관절 제한을 확인해야 합니다.

## 4. data2 설정 선택과 실행

```bash
# 개인 파일이 없는 환경에서만 준비
cp -n experiment.data2.example.json experiment.data2.local.json
export ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json
```

선택한 파일은 data1 local과 병합되지 않습니다. `dataset`의 기본 data2 경로는 원본 `data/raw/data2`, 분할 `data/splits_data2`, 결과 `outputs/data2/baseline`입니다. 단독·batch·nested 선택도 data1과 독립적입니다. 기본 파일로 돌아가려면 `unset ALICE_EXPERIMENT_CONFIG`를 실행하고 새 Python 프로세스를 시작합니다.

공유 example은 모델·특징을 비워 둡니다. local의 사용자 선택을 example로 초기화하지 마세요. 처음에는 보정이 필요 없는 관절 통계로 실행 흐름을 확인할 수 있습니다.

```json
"model": {
  "name": "extra_trees",
  "parameters": {"n_estimators": 100, "random_state": 42}
},
"feature_names": ["statistics"]
```

```bash
.venv/bin/python src/train_baseline.py cv
```

이것은 적용하라는 기본값이 아니라 선택 예시입니다. data2의 `statistics_joint_suffixes`는 팔·손목 7관절이며 좌우 모두의 mean/std/min/max를 사용합니다. source 하나는 56열, both는 112열입니다. `hand="right"`는 개방 특징의 작업 손이며 통계를 오른손으로 제한하지 않습니다. 단위가 unconfirmed여도 통계는 원시 기록 단위로 계산하지만 물리 검증까지 완료된 것은 아닙니다.

이 예시 결과는 `outputs/data2/baseline/statistics/56_features/extra_trees/cv_실행시각/`에 저장됩니다. 후보 비교는 data2 local의 `batch` 또는 `nested_cv`에 목록을 채운 뒤 같은 환경변수에서 실행합니다.

```bash
.venv/bin/python src/train_baseline.py batch-cv
.venv/bin/python src/train_baseline.py nested-cv
```

빈 후보 목록이면 안내 후 종료합니다. 단독 선택이 비어 있어도 해당 후보 목록이 완비되면 실행됩니다. 증강·중첩 선택·결과 해석과 저장 모델 Test는 [실험 가이드](experiment_guide.md)를 따릅니다.

분할은 이미 있어 다시 생성할 필요가 없습니다. 새 경로에서 처음 생성할 경우에만 아래 명령을 사용합니다. 기존 분할 폴더가 비어 있지 않으면 보호 오류가 납니다.

```bash
ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json PYTHONPATH=src \
  .venv/bin/python -m dataset_split
```

다른 seed를 시험할 때는 `dataset.split_dir`를 새 경로로 지정해 기존 구성을 보존합니다.

## 5. 오른손 개방 기준을 어떻게 정했는가

2026-12-06에 data2의 첫 세 파일인 **성공 3·4·6번**을 보고 local에 초기값을 입력했습니다. 모두 Development이지만 성공 세 개만 사용했으므로 다양한 실패 조건까지 대표하는 기준은 아닙니다. 약 2~3초 간격 영상과 오른손 state 시계열을 대조해 파지 유지와 개방 직후 구간을 골랐습니다.

| 에피소드 | 파지 유지 구간(초) | 개방 직후 구간(초) |
|---|---|---|
| 3 | 24.5~27.5 | 30.0~30.8 |
| 4 | 14.0~15.8 | 18.0~18.8 |
| 6 | 14.0~15.5 | 17.3~17.8 |

각 구간의 관절별 중앙값을 구한 뒤 세 에피소드에 같은 가중치를 줘 산술 평균했습니다. 전체 극값이나 action/state 평균이 아닙니다.

| 관절 | closed_positions | open_positions |
|---|---:|---:|
| `hand_index` | 0.5532833 | 0.0321000 |
| `hand_middle` | 0.6063667 | 0.0081667 |
| `hand_ring` | 0.5992000 | 0.0055000 |
| `hand_pinky` | 1.0963500 | −0.0001000 |

단위는 아직 원본 기록 단위입니다. 열릴 때 값이 감소하므로 네 손가락의 `closed_at_upper=true`를 입력했고, manual에서는 실제 closed/open_positions를 사용합니다. 진행도는 `(현재−closed)/(open−closed)`이며 음수 원본을 0으로 자르지 않았습니다. 세 에피소드에서 기준 5개와 50% 개방 시차, 총 6개 특징 추출을 확인했지만 검출 시각이 실제 물체 분리와 정확히 일치한다고 검증한 것은 아닙니다.

### 관찰 길이와 시험용 임계값

| 설정 | 당시 local 초기값 | 근거·한계 |
|---|---:|---|
| `opening_start_ratio` / `opening_complete_ratio` | 0.1 / 0.9 | 기존 진행도 비율 유지, 최적화하지 않음 |
| `opening_hold_seconds` | 0.1 s | 기존 값 유지. 약 0.107초 기록 간격의 영향 확인 필요 |
| `pre_opening_window_seconds` / `post_opening_window_seconds` | 2 / 1 s | 개방 시작 전 / 완료 후 기존 관찰 길이 |
| `post_release_window_seconds` | 0.4 s | 자동 단계 release 후 관찰 길이 |
| `post_opening_peak_window_seconds` | 0.2 s | 약 두 간격. 순간 최고점 해상도 한계 |
| `palm_tilt_axis` | z | 로컬 Z축 기울기를 보는 초기 후보. 손바닥 법선·물체 축으로 확정하지 않음 |
| `palm_motion_speed_threshold_m_s` | 0.01 m/s | rad 가정 FK에서 초기 대기 속력 99백분위 약 0.00072~0.00092보다 큰 시험값 |
| `palm_motion_hold_seconds` | 0.2 s | 약 두 간격의 지속 이동 후보 |
| `palm_path_min_travel_m` | 0.001 m | 이동 1mm 미만 경로 효율 계산을 피하는 후보 |
| `pre_opening_low_wrist_height_threshold_m` | −0.22 m | rad 가정 파지~개방 손목 높이의 에피소드별 10백분위 평균 약 −0.2246을 반올림 |
| `pre_opening_low_wrist_min_horizontal_speed_m_s` | 0.01 m/s | 수평 이동 구분 후보. 실제 상자 접촉으로 보정하지 않음 |
| `still_speed_threshold` | 0.01 기록단위/s | 정지 구분 후보이며 세 에피소드 평균 추정값은 아님 |

높이는 torso 기준이며 상자 높이가 아닙니다. FK 임계값은 rad 가정에 의존합니다. `position_unit=unconfirmed`, `finger_mapping_confirmed=false`, `validate_urdf_limits=false`는 유지했습니다. `stage_column=null`, `stage_names=[]`도 원본에 명시적 단계 라벨 열이 없으므로 유지했습니다. 자동 단계 특징과 CSV 라벨 기반 단계 시간은 구분합니다.

당시 local의 11개 특징에는 두 엄지 채널과 rad 단위를 요구하는 단계별 특징이 포함되어 있습니다. 초기 숫자를 채웠다고 전체 CV가 준비된 것은 아닙니다. 같은 범위라도 data1 보정값을 가져와 대체하지 않습니다.

## 6. URDF 범위 검사를 켜도 되는가

현재는 **false를 유지**합니다. 2026-12-06 Development 35개만 대상으로 숫자를 rad로 가정하고, 네 손가락을 URDF proximal joint에 조건부 대응해 비교했습니다. Test는 사용하지 않았고 허용 오차 0.000001도 변경하지 않았습니다. 범위 비교는 단위·기구 대응의 검증 완료를 뜻하지 않습니다.

| 입력과 부위 | 범위 밖 값 / 검사 값 | 최대 초과량(rad 가정) |
|---|---:|---:|
| 좌우 state/action 팔·손목 7관절 | 각각 0 / 48,034 | 0 |
| 왼손 state 네 손가락 | 2,304 / 27,448 | 0.0129 |
| 오른손 state 네 손가락 | 768 / 27,448 | 0.3764 |
| 왼손 action 네 손가락 | 38 / 27,448 | 0.1607963 |
| 오른손 action 네 손가락 | 5,989 / 27,448 | 0.1607963 |

오른손 state의 소지는 35개 모두에서 후보 하한 0보다 작았고 전체 최솟값은 −0.3764였습니다. 검지 −0.0709, 중지 −0.0105, 약지 −0.1315도 관측했습니다. 단순 반올림 오차로 전체 위반을 설명하기 어렵습니다. 원인이 단위·관절 대응·시뮬레이터 제한 중 무엇인지는 이 비교만으로 결정하지 않습니다.

현재 true로 바꾸면 먼저 rad 단위 요구에서 중단됩니다. 단위와 손가락 대응까지 확인한 뒤에도 실제 범위 위반이 있으면 종료합니다. 이 옵션은 관절 위치 검사이며 성공·실패 판정이나 값 보정 기능이 아닙니다. 통과시키기 위해 확인 플래그를 임의로 켜거나 원본을 클리핑하거나 허용 오차를 키우지 않습니다.

세부 결과는 [URDF 검사 기록](../outputs/data2/analysis/urdf_limits/20261206_080253/assessment.md)과 같은 폴더의 `development_joint_limits.csv`에 있습니다. outputs는 Git 제외여서 다른 환경에는 없을 수 있습니다.

## 7. 다음 실험까지 확인할 것

수집 코드·시뮬레이터 모델에서 엄지 대응, state/action 각각의 단위·스케일·영점·관절 제한을 확인하고, 해당 로봇의 링크·고정 변환·축이 현재 URDF와 같은지 대조합니다. 그 다음 영상과 개방 구간·FK 이동을 확인하고 Development에서 특징을 비교합니다. 범위 안인 팔 관절도 FK 높이의 실제 일치까지 보장하지는 않습니다.

산점도는 같은 data2 설정과 명시한 실행 OOF를 사용합니다. 증강은 매핑된 원본 컬럼에 적용하며 단위와 custom 보정을 확인한 뒤 사용합니다. 증강 미리보기는 data2 Fold 1 Train과 `outputs/data2/analysis/augmentation_preview/`를 사용합니다. 통계 특징의 시계열 증강은 지원하지 않습니다.

CV·batch·nested 스냅샷과 저장 모델은 데이터셋·매핑·특징 순서를 보존합니다. 기본 Test는 `data/splits_data2/test.csv`이며 최종 구성을 정한 뒤 요청한 범위에서만 평가합니다. data1 모델을 이름만 맞춘 data2 입력에 바로 적용해 같은 조건의 성능으로 해석하지 않습니다.

이번 준비 검증에서는 실제 data2 모델 학습·Test 평가를 실행하지 않았습니다. 실제 원본에서는 통계 35개×56열과 보정 에피소드 특징 추출을, 실행 모드 연결은 합성 데이터로 확인했습니다. 이 문서의 수치와 초기값은 성능 개선을 입증한 결과가 아닙니다.

## 8. 9.3Hz 입력의 후속 수정

앞의 세 에피소드 공통 수동 보정은 초기 탐색 기록입니다. 후속 실행에서 들기 단계 1샘플과 개방 미검출을 확인해, data2 local에는 아래 **별도 방식**을 적용했습니다. data1 local과 공유 example은 기존 방식과 미선택 초 설정을 유지합니다.

```json
"opening_reference_mode": "episode_tail",
"opening_reference_tail_seconds": 0.5,
"opening_reference_closed_quantile": 0.9,
"opening_event_selection": "last",
"phase_segmentation_mode": "time_based",
"phase_smoothing_seconds": 0.2,
"phase_grasp_hold_seconds": 0.2,
"phase_transition_hold_seconds": 0.1
```

7샘플 평활화가 9.3Hz에서 약 0.75초로 길어지는 문제는 실제 시간폭 0.2초로 바꿨습니다. 동시에 에피소드 3·11의 앞선 잡기 재시도를 놓기로 선택하는 문제가 있어 마지막 완료 개방을 선택합니다. 에피소드별 파지 깊이와 종료 손 자세가 달라 닫힘은 각 관절의 방향별 90백분위, 열림은 종료 전 0.5초 중앙값으로 정합니다. 이는 0.9 완료 조건을 완화하거나 미검출을 0으로 채운 처리가 아닙니다. ‘완전 열림’에서 ‘종료 손 자세’로 정규화 기준이 바뀐 별도 계산 정의입니다.

당시 local의 state 오른손 엄지는 `right_thumb → hand_thumb_p`, `right_thumb_aux → hand_thumb_y`로 연결했습니다. 당시에는 오른손 state부터 연결했으며, 현재 좌우 state/action 대응은 3절의 공통 매핑을 따릅니다. 사용자 지정 `position_unit=rad`도 유지했지만 표시 자체로 물리 검증이 끝난 것은 아닙니다.

초 기반 단계에서는 이송 Y 속도를 잡기 유지 종료~개방 시작 전의 전체 이송에서 계산하고, release 후 최대 각속력은 공통 개방 완료를 기준으로 합니다. 따라서 기존 carry_right만의 평균 및 닫힘 하강 release 특징과 같은 수치라고 가정하지 않습니다. 자세한 경계·수식·미검출 정책은 [특징 정의](../src/features/README.md#저주기-입력의-초-기반-단계와-에피소드-보정)에 있습니다.

모델·11개 특징 목록·분할·정답·증강 선택은 유지했습니다. Development 35개 모두에서 11개 특징을 추출할 수 있었고, 3번은 개방 완료 약 29.43초, 11번은 약 24.60초로 대표 영상의 최종 놓기 부근을 선택했습니다. 모든 영상의 접촉·분리 시점을 검증한 것은 아닙니다. 종료 구간이 열린 자세라는 가정과 마지막 개방 선택은 다른 작업에도 자동으로 타당하지 않으며, 분류 성능 개선도 아직 평가하지 않았습니다. 기존 결과는 보존하고 다음 명령으로 새 CV를 실행합니다.

```bash
ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json .venv/bin/python src/train_baseline.py cv
```

## 9. 다섯 손가락 선택 후 점검

후속 요청에 따라 data2 local의 검출 목록에 `hand_thumb_p`를 추가해 검지·중지·약지·소지·엄지 pitch의 5관절로 바꿨습니다. state의 `right_thumb`와 action의 `right_thumb`를 각각 공통 pitch 컬럼에 연결했으며 yaw는 검출 목록에 넣지 않았습니다. 모델·특징 목록과 나머지 보정 설정은 유지했습니다.

이에 따라 손가락 전체 평균 속력과 초 기반 단계의 정규화 닫힘 신호도 5관절을 사용합니다. 위 8절의 35개 추출 성공은 이전 **4관절 조건**의 기록입니다. 새 5관절 사전 점검은 12개 전체 특징 계산 성공·21개 동시 닫힘 미관측·2개 들기 샘플 부족입니다. 현재 보정이 엄지 pitch에 맞는지 추가 확인이 필요하며, 학습·CV·Test는 실행하지 않았습니다.

엄지 pitch 기준 후속 점검에서는 3·4·6번의 state 파지 중앙값이 0/-0.0058/-0.0073, 개방 직후는 0.0002/0.0002/0.0001임을 확인했습니다. 이에 따라 엄지의 `closed_at_upper=false`를 적용했습니다. 현재 자동 보정에서 엄지의 실제 닫힘 기준은 에피소드별 10백분위, 열림은 종료 전 0.5초 중앙값입니다. 수동 기준에는 평균 -0.0043667/0.0001667을 백업으로 기록했습니다. 추가한 `opening_reference_fallback_suffixes=["hand_thumb_p"]` 설정은 엄지의 에피소드별 보정 범위가 1e-6 이하일 때만 이 저장 기준을 대신 사용합니다. 나머지 관절은 계속 에피소드별 기준을 사용합니다.

이 방향을 적용한 후속 사전 점검은 24개 계산 성공·8개 엄지 변화 범위 부족·2개 개방 시작 미검출·1개 들기 샘플 부족입니다. 관절값이 거의 고정이거나 기록 정밀도에 가까운 차이만 있는 사례가 남아 전체 CV는 아직 실행할 수 없습니다. 성공 수 증가는 분류 성능 개선이 아니라 특징 추출 가능 여부입니다.
