RBF SVM 5개 vs 8개 특징 OOF 산점도

baseline_5: 기존5개 모델의 10개 특징쌍
extended_8_common_5: 8개로 학습한 모델의 오류를 공통5개 축의 동일10개 쌍으로 표시
extended_8_all: 8개 모델의 전체28개 특징쌍
각 폴더 pairwise_oof_errors.pdf를 먼저 비교하세요. labels.pdf는 실제 정답 분포입니다.
공통5개 좌표는 같고 오분류 표시가 달라집니다. 5개 축으로 8개 모델을 재학습한 것이 아닙니다.
빨간X=실제실패, 파란원=실제성공, 검은테두리=OOF오류. 모델 결정경계나 확률은 표시하지 않습니다.
두 결과 모두 40개·오류7개. F35와 S20은 개선, F11/F12는 악화.
changed_predictions.csv에서 정확한 에피소드를 확인하세요.
PNG preview는 각PDF 첫페이지만 담습니다.
