# 로봇 관절 사양

`alice_m1_urdf/ALICE_M1_ROBOT_INFO.md`의 해석을 참고하고, 정확한 수치는
`alice_m1_urdf/alice_m1.urdf`에서 직접 읽습니다. 문서의 반올림된 숫자를 복사하지 않습니다.

| 파일 | 역할 |
|---|---|
| `joints.py` | 관절 사양 데이터 구조, XML 로딩, CSV 별칭 대응, 위치 범위 검사, 명시적 끝점 기준 생성, 실험용 사양 스냅샷 생성 |
| `__init__.py` | 로봇 사양 패키지 구성 파일 |
| `README.md` | 사용 방법과 해석 범위 |

## 제공 정보

`load_joint_info()`는 URDF 이름으로 조회하는 변경 불가능한 대응표를 반환합니다.
각 `JointInfo`에는 이름·유형, 부모/자식 링크, 회전축, 원점 xyz/rpy,
위치 하한·상한, 최대 속도, effort, mimic 대상·배율·오프셋이 있습니다.
`independent`는 고정 및 mimic 관절을 제외하며 `range_rad`는 상한−하한입니다.
위치는 rad, 속도는 rad/s, effort는 회전 관절에서 N·m입니다.
팔·머리·독립 몸통 effort는 문서상 피크 토크이며 연속 정격이 아닙니다.
고정 관절에 쓰인 limit는 사용하지 않고 연속 회전 관절의 위치 범위는 `None`으로 둡니다.
미정의 속도·effort 역시 `None`입니다. mimic을 독립 관절로 취급하지 않습니다.

```python
from robot.joints import load_joint_info

joint = load_joint_info()["l_wr_r"]
print(joint.lower, joint.upper, joint.velocity, joint.effort)
```

CSV의 팔 관절 이름은 URDF와 같습니다. 손가락 별칭은 다음의 **대응 후보**이며
제공된 URDF와 설명 문서만으로 CSV 수집 인터페이스의 단위·스케일·오프셋까지 확정할 수 없습니다.

| CSV suffix | URDF suffix (left_/right_ 접두사) |
|---|---|
| `hand_index` | `index_proximal_joint` |
| `hand_middle` | `middle_proximal_joint` |
| `hand_pinky` | `pinky_proximal_joint` |
| `hand_ring` | `ring_proximal_joint` |
| `hand_thumb_y` | `thumb_metacarpal_joint` |
| `hand_thumb_p` | `thumb_proximal_joint` |

## 기존 특징 코드에 적용하는 방법

`FeatureConfig`와 학습 코드의 관절 목록이 이 모듈의 목록을 참조합니다.
실험마다 `robot_joint_info.json`에 전체 URDF 관절 사양, 원본 경로, SHA-256 및 단위를 저장합니다.
최종 `model.joblib`에도 같은 사양이 포함됩니다.

실제 학습 설정은 `src/features/config.py`의 `FEATURE_CONFIG`입니다.
기존 데이터의 단위가 미확정이므로 범위 검사는 기본적으로 꺼져 있습니다.
CSV 값이 URDF와 같은 rad 좌표임을 확인했다면 다음을 설정하세요.

```python
position_unit="rad",
validate_urdf_limits=True,
finger_mapping_confirmed=True,  # 위 손가락 대응과 좌표를 수집 코드에서 확인한 경우
joint_limit_tolerance_rad=1e-6,
```

동작 특징 CSV 로더와 통계 특징 추출 양쪽에서 범위를 검사합니다.
범위를 벗어나면 컬럼명·행 인덱스·값·허용 범위를 오류에 표시합니다.
데이터를 자동 클리핑하지 않으며 URDF 속도·토크를 측정 데이터에 강제로 적용하지 않습니다.

### 개방 기준은 물리적 한계와 별도

기본 `opening_calibration="manual"`은 실제 파지 시 측정한 `closed_positions`,
`open_positions`를 사용합니다. 이 값은 여전히 직접 지정해야 합니다.
URDF에는 물병을 잡은 자세, 손가락이 열리는 CSV 값의 방향, 정지 판정 속력이 없습니다.

URDF 끝점을 사용하려면 해당 데이터의 매핑·단위·개방 방향을 확인한 뒤 명시적으로 선택합니다.
다음은 **검지가 상한에서 닫히고 하한에서 열리는 것으로 확인한 경우의 설정 예시**입니다.

```python
finger_joint_suffixes=("hand_index",),
position_unit="rad",
finger_mapping_confirmed=True,
opening_calibration="urdf_limits",
closed_at_upper={"hand_index": True},
closed_positions={},
open_positions={},
```

여러 손가락을 사용하면 각각 `closed_at_upper`를 지정합니다.
`True`는 닫힘=상한/열림=하한, `False`는 닫힘=하한/열림=상한입니다.
끝점 모드와 수동 기준값은 동시에 지정할 수 없습니다.
끝점 기준은 물리적 전체 범위 기준이며 실제 파지·물체 분리 완료와 같다는 보장은 없습니다.
정지 속력 `still_speed_threshold`도 URDF 최대 속도에서 자동 추정하지 않습니다.

`__pycache__/`는 Python 자동 생성 캐시입니다.
