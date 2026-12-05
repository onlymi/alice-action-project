# 문서 안내

일상적인 실험 변경은 코드 대신 `experiment.local.json`에서 합니다. 아래 순서로 필요한 문서를 찾으세요.
예시 설정은 사용법 설명이며 현재 개인 로컬 설정이나 최적 파라미터를 뜻하지 않습니다.

| 작업 | 문서 |
|---|---|
| data2 전용 설정·분할·입력 매핑·CV 실행 | [data2 사용법](data2_usage.md) |
| 설정 파일 준비·단독 CV·우선순위·모델 가중치 | [로컬 실험 설정](local_experiment_config.md) |
| 그룹 × 모델 비교·그룹별 증강·결과와 시간 기록 | [batch CV](batch_cv_usage.md) |
| 시간 구간·손가락 위치·FK 높이/속력·엄지 타이밍 | [특징 가이드](feature_guide.md) |
| 저장 OOF의 모든 특징 쌍과 오류 확인 | [산점도](feature_scatter_usage.md) |
| K-means Fold별 군집·PCA·오분류 그림 | [K-means 시각화](kmeans_visualization.md) |
| 부드러운 잡음·Train 전용 증강·시계열 보존 | [증강 패키지 사용법](../src/augmentation/README.md) |
| 모델 종류·기본 파라미터·확장 | [모델 패키지](../src/models/README.md) |
| 소스 구조·실행 진입점 | [소스 안내](../src/README.md) |

## 보정 근거와 과거 실험 기록

- [기존 데이터와 2차 데이터 비교](analysis/data1_data2_comparison.md): 환경·작업 손·CSV·기록 주기·보정 및 코드 적용 차이.
- [에피소드 1의 개방 보정 근거](analysis/episode_000001_calibration.md): 영상·CSV 관측과 보정의 한계.
- [보정 통계 CSV](analysis/episode_000001_state_calibration.csv): 당시 기준값의 수치 근거.
- [과거 custom 실험 요약](analysis/custom_results_summary.md): 특정 시점의 보관 기록이며 최신 최고 성능표가 아닙니다.
- 최신 실행은 `outputs/baseline/`, 생성한 PDF와 근거 목록은 `outputs/reports/날짜_시간/`, 진단 그림은 `outputs/analysis/`에 있습니다.
  outputs는 Git 제외 자료이므로 다른 환경에는 없을 수 있습니다.

## 문서 통합

기존 `pre_opening_finger_positions.md`와 `spatial_opening_features.md`는 특징 가이드로 통합했습니다.
중복된 batch 설정·시간 설명은 batch CV 문서에서 관리합니다. 실험 수치와 보정 기록은 사용법과 분리해 보존합니다.
