# 배포용 분류 학습

배포 명령은 설정에 지정된 원본 전체와 재생성한 증강 특징으로 분류 파이프라인을
한 번 학습합니다. 기존 Development·Test 목록은 원본 일치와 포함 여부 확인에 사용합니다.
기존 Test가 학습에 포함되므로 이 결과는 독립 Test 평가가 아닙니다.

프로젝트 루트에서 환경별 설정 파일을 명시합니다.

```bash
PYTHONPATH=src .venv/bin/python -m training.deployment --config experiment.deployment.real.local.json
```

Real 로컬 설정은 G2L-S5의 저장 스냅샷에서 특징 설정과 모델·증강 파라미터를 가져옵니다.
`reference_snapshot`을 지정하면 실행 시 해당 값과 최종 모델 파라미터를 대조합니다.
재사용할 때는 JSON의 `domain`, `dataset`, `raw_dir`, `split_dir`, `output_dir`,
`expected_counts`, `feature_names`, `feature_config`, `model`, `augmentation`을
대상 환경에 맞게 지정합니다. 결과가 이미 존재하면 중단합니다.

`training_manifest.csv`와 `training_features.csv`는 행 순서가 같습니다.
증강 행의 `path`는 결과 디렉터리 기준이며 원본 경로는 프로젝트 루트 기준입니다.

신뢰할 수 있는 모델 파일을 불러온 뒤 저장된 설정과 순서로 추론합니다.

```python
from pathlib import Path

import joblib
from features.extractor import extract_episode_features
from features.schema import FeatureConfig

artifact = joblib.load("outputs/deployment/real/model.joblib")
names = artifact["feature_names"]
config = FeatureConfig(**artifact["feature_config"])
values = extract_episode_features(Path("new_episode.csv"), config, feature_names=names)
X = [[values[name] for name in names]]
label = artifact["pipeline"].predict(X)[0]
probabilities = dict(zip(artifact["pipeline"].classes_, artifact["pipeline"].predict_proba(X)[0]))
```

파이프라인이 스케일을 적용하며, 클래스는 실패 0·성공 1입니다.
