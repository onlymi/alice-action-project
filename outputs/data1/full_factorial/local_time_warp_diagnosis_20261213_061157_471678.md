# Local Time Warp 개별 CV 중단 기록

기존 Train 특징 CSV, 증강 특징 캐시 및 삽입 계획을 읽어 비교했습니다. 새 특징 계산, 증강 생성 및 모델 학습은 수행하지 않았습니다.

| Seed | 특징 그룹 | 모델 | 원본 | 원본 edge, 삽입 행 수 | 특징 최대 절대 차이 |
| --- | --- | --- | --- | --- | --- |
| 42 | Group 1 | Logistic Regression | fail/episode_000001.csv | 198, 2행 | 0 |
| 42 | Group 2 | RBF-SVM | fail/episode_000006.csv | 304, 1행 | 0 |
| 42 | Group 3 | RBF-SVM | fail/episode_000006.csv | 304, 1행 | 0 |

세 조건 모두 복제 수 1, Fold 1에서 allclose 검사에 해당해 중단됐습니다. 비교한 저장 수치의 각 특징 최대 절대 차이는 0입니다.

실패 로그 경로

- seed_42/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_0e41998a353240dda1e16a79cab3aa87/experiment_log.md
- seed_42/group2/rbf_svm/local_time_warp_1/cv/attempt_326715e064ea48388218ccda3788a419/experiment_log.md
- seed_42/group3/rbf_svm/local_time_warp_1/cv/attempt_ca7d9f596fff425c9b3bf6dc38936bce/experiment_log.md

확정된 docs/analysis/data1_full_factorial_design.md는 unchanged 오류를 실패로 기록하고 완료 처리하지 않도록 지정합니다. 기존 src/augmentation/training.py와 전용 캐시 구현에도 동일한 중단 검사가 있습니다. 전체 배치는 네 증강 조건의 개별 CV 성공을 요구하며 Test는 전체 180개 CV 완료 후에만 가능합니다.

현재 완료는 Seed 42의 CV 4조건, fit 시작 20회입니다. 전체 Batch CV, Test 및 결과 보고서는 미완료입니다.

## 후속 처리

사용자는 특징값 차이가 없는 증강 복제본도 학습에 포함하도록 승인했습니다. 세 기존 실패 조건은 Local Time Warp 조건을 바꾸지 않고 재실행해 CV 완료 처리됐습니다. 변경된 실행 경로는 동일 특징 복제본을 feature_unchanged=true로 감사 파일에 기록하며 Train 또는 Development 학습 행에 포함합니다. 전체 Data1 실험은 CV 180개와 Test 180개 완료 및 결과 파일 검증을 마쳤습니다. 자세한 수치와 재실행 경로는 reports/seed_42.md 및 종합 보고서에 반영했습니다.
