# K-means 군집 시각화

![군집 분할](kmeans_clusters.png)

- 색상: 군집 번호. X: 실제 실패, 원: 실제 성공, 별: Train에서 학습한 군집 중심.
- 왼쪽: Train, 오른쪽: 검증 또는 Test. 검은 테두리: 군집 라벨 예측 오류.
- C번호는 성공·실패 라벨이 아닙니다. 대응과 F/S 개수는 Train에서만 결정됩니다.
- Fold마다 중심·정규화·군집 번호가 다릅니다. 번호를 Fold 간 직접 비교하지 마세요.
- 1~2개 특징은 원래 단위 축과 정규화 거리 기준 분할 영역을 표시합니다.
- 3개 이상 특징은 Train 기준 PCA 투영입니다. 색은 전체 특징 공간에서 배정하며 영역은 그리지 않습니다.
- cluster_assignments.csv: 전체 에피소드의 군집·예측·오류, cluster_centers.csv: 원 단위 중심.
- cluster_info.json: Train 군집별 실제 라벨 개수·라벨 대응·특징 설정·정규화 값.
- kmeans_pipeline.joblib: 해당 Fold의 학습된 파이프라인. 그림을 위해 재학습하지 않습니다.
