중요 실험 결과 모음

선정 기준: 기준 모델/최종 Test, 주요 특징·증강 비교, 엄지 결합 효과와 반례, FK·영상 검증.
원본 결과는 유지하고 폴더 전체를 복사했습니다. outputs 아래 baseline/analysis/reports 등의 상대 구조를 유지했습니다.
낮아진 비교 결과도 포함했습니다. 모든 과거 실행의 전체 백업은 아닙니다.
보고서의 다른 실행 경로와 CSV의 원본 경로는 당시 기록 그대로입니다. raw 데이터는 이 모음에 포함하지 않았습니다.
각 폴더의 model.joblib 등 파일은 전부 포함됩니다. 저장하지 않았던 증강 시계열은 새로 만들지 않았습니다.

먼저 볼 자료: reports/2026-11-27_01-03-27/의 최신 PDF.
최종 모델: baseline/custom/5_features/rbf_svm/test_20261126_034351_060654/model.joblib

선정 폴더:
baseline/custom/5_features/rbf_svm/cv_20261126_025515_716535
  기존5개 RBF 기준: OOF82.5%, 실패12/17
baseline/custom/5_features/rbf_svm/test_20261126_034351_060654
  최종 모델과 고정Test 기준
baseline/custom/5_features/rbf_svm/cv_20261126_032204_373269
  C=0.1 과소적합 비교 근거
baseline/custom/5_features/rbf_svm/cv_20261126_032219_519175
  C=10 과적합 비교 근거
baseline/custom/5_features/rbf_svm/cv_20261126_052214_817408
  첫 증강1개: 기존과 OOF예측 동일
baseline/custom/5_features/rbf_svm/cv_20261126_133712_896148
  증강5개: 성능 악화 비교 근거
baseline/batch_cv/20261126_153730_068098
  기준/후보 특징 × 증강 A-D 28개 비교
baseline/batch_cv/20261127_000544_240067
  높이·공간 속력·엄지 진행속도 추가28개 비교
baseline/batch_cv/20261127_001440_016600
  공간·엄지5개 단독 성능 한계 비교
baseline/batch_cv/20261127_005037_532216
  엄지3개 특징 단독·결합과9모델36개 비교
baseline/custom/5_features/knn/cv_20261127_005523_892534
  5-NN/3-NN 기존5개 기준: 엄지3개 추가 효과 비교용
baseline/custom/5_features/knn/cv_20261127_005532_433561
  5-NN/3-NN 기존5개 기준: 엄지3개 추가 효과 비교용
baseline/custom/8_features/knn/cv_20261127_005731_070566
  기존5개+엄지3개 결합: 모델별 기준과 비교
baseline/custom/8_features/knn/cv_20261127_005741_067147
  기존5개+엄지3개 결합: 모델별 기준과 비교
baseline/custom/8_features/lda/cv_20261127_005754_330641
  기존5개+엄지3개 결합: 모델별 기준과 비교
baseline/custom/8_features/linear_svm/cv_20261127_005913_660192
  기존5개+엄지3개 결합: 모델별 기준과 비교
baseline/custom/8_features/rbf_svm/cv_20261127_005851_942790
  기존5개+엄지3개 결합: 모델별 기준과 비교
analysis/fk_thumb_validation/20261127_002853
  FK·엄지 시계열·영상 대조 진단 자료
feature_audit
  Development 특징 점검표
reports/2026-11-26_03-41-53
  하이퍼파라미터 비교 보고서와 근거
reports/test_2026-11-26_03-54-45
  최종Test 보고서와 근거
reports/2026-11-26_13-51-03
  새 특징·증강 실험 보고서와 근거
reports/2026-11-27_01-03-27
  최신 후속 실험 전체 보고서와 근거

합계: 23개 폴더, 1976개 파일, 24.4 MiB.
각 복사 파일 SHA256 검증 완료. 상세 목록: selection_manifest.json.
