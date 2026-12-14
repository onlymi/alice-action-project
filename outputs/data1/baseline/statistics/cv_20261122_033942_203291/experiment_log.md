# LDA 기준 실험 로그

- 시작 시각: 2026-11-22T03:39:42+09:00
- 실행 모드: `cv`
- 특징 모드: `statistics`
- 특징 버전: `statistics_v1`
- 모델: LDA
- Solver: `lsqr`
- Shrinkage: `auto`
- 정규화: `StandardScaler`
- 특징 수: 104
- 특징: mean__action.l_sh_p, mean__action.l_sh_r, mean__action.l_sh_y, mean__action.l_el_p, mean__action.l_wr_y, mean__action.l_wr_p, mean__action.l_wr_r, mean__action.l_hand_index, mean__action.l_hand_middle, mean__action.l_hand_pinky, mean__action.l_hand_ring, mean__action.l_hand_thumb_y, mean__action.l_hand_thumb_p, mean__action.r_sh_p, mean__action.r_sh_r, mean__action.r_sh_y, mean__action.r_el_p, mean__action.r_wr_y, mean__action.r_wr_p, mean__action.r_wr_r, mean__action.r_hand_index, mean__action.r_hand_middle, mean__action.r_hand_pinky, mean__action.r_hand_ring, mean__action.r_hand_thumb_y, mean__action.r_hand_thumb_p, std__action.l_sh_p, std__action.l_sh_r, std__action.l_sh_y, std__action.l_el_p, std__action.l_wr_y, std__action.l_wr_p, std__action.l_wr_r, std__action.l_hand_index, std__action.l_hand_middle, std__action.l_hand_pinky, std__action.l_hand_ring, std__action.l_hand_thumb_y, std__action.l_hand_thumb_p, std__action.r_sh_p, std__action.r_sh_r, std__action.r_sh_y, std__action.r_el_p, std__action.r_wr_y, std__action.r_wr_p, std__action.r_wr_r, std__action.r_hand_index, std__action.r_hand_middle, std__action.r_hand_pinky, std__action.r_hand_ring, std__action.r_hand_thumb_y, std__action.r_hand_thumb_p, min__action.l_sh_p, min__action.l_sh_r, min__action.l_sh_y, min__action.l_el_p, min__action.l_wr_y, min__action.l_wr_p, min__action.l_wr_r, min__action.l_hand_index, min__action.l_hand_middle, min__action.l_hand_pinky, min__action.l_hand_ring, min__action.l_hand_thumb_y, min__action.l_hand_thumb_p, min__action.r_sh_p, min__action.r_sh_r, min__action.r_sh_y, min__action.r_el_p, min__action.r_wr_y, min__action.r_wr_p, min__action.r_wr_r, min__action.r_hand_index, min__action.r_hand_middle, min__action.r_hand_pinky, min__action.r_hand_ring, min__action.r_hand_thumb_y, min__action.r_hand_thumb_p, max__action.l_sh_p, max__action.l_sh_r, max__action.l_sh_y, max__action.l_el_p, max__action.l_wr_y, max__action.l_wr_p, max__action.l_wr_r, max__action.l_hand_index, max__action.l_hand_middle, max__action.l_hand_pinky, max__action.l_hand_ring, max__action.l_hand_thumb_y, max__action.l_hand_thumb_p, max__action.r_sh_p, max__action.r_sh_r, max__action.r_sh_y, max__action.r_el_p, max__action.r_wr_y, max__action.r_wr_p, max__action.r_wr_r, max__action.r_hand_index, max__action.r_hand_middle, max__action.r_hand_pinky, max__action.r_hand_ring, max__action.r_hand_thumb_y, max__action.r_hand_thumb_p
- 증강: 없음

## 실행 출력

```text
특징 버전: statistics_v1
특징 모드: statistics
입력 종류: action
특징 수: 104
사용 범위: 좌우 관절 전체 26개

사용한 특징:
- mean__action.l_sh_p
- mean__action.l_sh_r
- mean__action.l_sh_y
- mean__action.l_el_p
- mean__action.l_wr_y
- mean__action.l_wr_p
- mean__action.l_wr_r
- mean__action.l_hand_index
- mean__action.l_hand_middle
- mean__action.l_hand_pinky
- mean__action.l_hand_ring
- mean__action.l_hand_thumb_y
- mean__action.l_hand_thumb_p
- mean__action.r_sh_p
- mean__action.r_sh_r
- mean__action.r_sh_y
- mean__action.r_el_p
- mean__action.r_wr_y
- mean__action.r_wr_p
- mean__action.r_wr_r
- mean__action.r_hand_index
- mean__action.r_hand_middle
- mean__action.r_hand_pinky
- mean__action.r_hand_ring
- mean__action.r_hand_thumb_y
- mean__action.r_hand_thumb_p
- std__action.l_sh_p
- std__action.l_sh_r
- std__action.l_sh_y
- std__action.l_el_p
- std__action.l_wr_y
- std__action.l_wr_p
- std__action.l_wr_r
- std__action.l_hand_index
- std__action.l_hand_middle
- std__action.l_hand_pinky
- std__action.l_hand_ring
- std__action.l_hand_thumb_y
- std__action.l_hand_thumb_p
- std__action.r_sh_p
- std__action.r_sh_r
- std__action.r_sh_y
- std__action.r_el_p
- std__action.r_wr_y
- std__action.r_wr_p
- std__action.r_wr_r
- std__action.r_hand_index
- std__action.r_hand_middle
- std__action.r_hand_pinky
- std__action.r_hand_ring
- std__action.r_hand_thumb_y
- std__action.r_hand_thumb_p
- min__action.l_sh_p
- min__action.l_sh_r
- min__action.l_sh_y
- min__action.l_el_p
- min__action.l_wr_y
- min__action.l_wr_p
- min__action.l_wr_r
- min__action.l_hand_index
- min__action.l_hand_middle
- min__action.l_hand_pinky
- min__action.l_hand_ring
- min__action.l_hand_thumb_y
- min__action.l_hand_thumb_p
- min__action.r_sh_p
- min__action.r_sh_r
- min__action.r_sh_y
- min__action.r_el_p
- min__action.r_wr_y
- min__action.r_wr_p
- min__action.r_wr_r
- min__action.r_hand_index
- min__action.r_hand_middle
- min__action.r_hand_pinky
- min__action.r_hand_ring
- min__action.r_hand_thumb_y
- min__action.r_hand_thumb_p
- max__action.l_sh_p
- max__action.l_sh_r
- max__action.l_sh_y
- max__action.l_el_p
- max__action.l_wr_y
- max__action.l_wr_p
- max__action.l_wr_r
- max__action.l_hand_index
- max__action.l_hand_middle
- max__action.l_hand_pinky
- max__action.l_hand_ring
- max__action.l_hand_thumb_y
- max__action.l_hand_thumb_p
- max__action.r_sh_p
- max__action.r_sh_r
- max__action.r_sh_y
- max__action.r_el_p
- max__action.r_wr_y
- max__action.r_wr_p
- max__action.r_wr_r
- max__action.r_hand_index
- max__action.r_hand_middle
- max__action.r_hand_pinky
- max__action.r_hand_ring
- max__action.r_hand_thumb_y
- max__action.r_hand_thumb_p

설정:
{
  "hand": "right",
  "source": "action",
  "timestamp_column": "timestamp",
  "timestamp_scale_to_seconds": 1.0,
  "position_unit": "unconfirmed",
  "finger_joint_suffixes": [
    "hand_index",
    "hand_middle",
    "hand_pinky",
    "hand_ring",
    "hand_thumb_y",
    "hand_thumb_p"
  ],
  "wrist_joint_suffixes": [
    "wr_y",
    "wr_p",
    "wr_r"
  ],
  "arm_joint_suffixes": [
    "sh_p",
    "sh_r",
    "sh_y",
    "el_p"
  ],
  "opening_start_ratio": 0.1,
  "opening_complete_ratio": 0.9,
  "opening_hold_seconds": 0.1,
  "pre_opening_window_seconds": 0.5,
  "post_opening_window_seconds": 0.5,
  "post_velocity_group": "wrist",
  "closed_positions": {},
  "open_positions": {}
}

========================================
Fold 1
Train: (32, 104)
Valid: (8, 104)
Train accuracy: 0.9688

[Fold 1 Valid]
accuracy: 0.6250
balanced_accuracy: 0.5667
macro_f1: 0.5636
failure_recall: 0.3333
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 2]
 [1 4]]

========================================
Fold 2
Train: (32, 104)
Valid: (8, 104)
Train accuracy: 1.0000

[Fold 2 Valid]
accuracy: 0.8750
balanced_accuracy: 0.9000
macro_f1: 0.8730
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [1 4]]

========================================
Fold 3
Train: (32, 104)
Valid: (8, 104)
Train accuracy: 0.9688

[Fold 3 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6333
macro_f1: 0.6190
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [2 3]]

========================================
Fold 4
Train: (32, 104)
Valid: (8, 104)
Train accuracy: 0.9688

[Fold 4 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [2 2]]

========================================
Fold 5
Train: (32, 104)
Valid: (8, 104)
Train accuracy: 1.0000

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [1 3]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.6750 ± 0.1118
balanced_accuracy: 0.6700 ± 0.1313
macro_f1: 0.6588 ± 0.1222
failure_recall: 0.6500 ± 0.2528

[Development 전체 OOF]
accuracy: 0.6750
balanced_accuracy: 0.6714
macro_f1: 0.6698
failure_recall: 0.6471
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[11  6]
 [ 7 16]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/statistics/cv_20261122_033942_203291

```

## 실행 상태

- 상태: 성공
- 종료 시각: 2026-11-22T03:39:42+09:00
- 실행 시간: 0.44초
