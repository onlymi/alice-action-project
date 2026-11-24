"""batch-cv 전용 설정. 단일 cv/test 설정과 독립적으로 선택합니다."""
from models import ModelConfig

# 사용할 그룹/모델만 남기거나 주석 처리하세요. CLI에서 일부만 선택할 수도 있습니다.
# 키는 결과 폴더와 비교 표에 사용하므로 영문·숫자·밑줄·하이픈으로 지정합니다.
# 빈 그룹은 오류입니다. 통계 특징 104개는 ("statistics",)로 명시합니다.
FEATURE_GROUPS: dict[str, tuple[str, ...]] = {
    "A_arm": ("post_opening_arm_speed",),
    "B_wrist": ("post_opening_wrist_speed",),
    "C_wrist_arm": ("post_opening_wrist_speed", "post_opening_arm_speed"),
    "D_time_wrist_arm": (
        "opening_duration_s", "post_opening_wrist_speed", "post_opening_arm_speed",
    ),
}

# 같은 모델도 커널·파라미터가 다르면 서로 다른 키로 등록할 수 있습니다.
MODEL_VARIANTS: dict[str, ModelConfig] = {
    "lda": ModelConfig(name="lda"),
    "linear_svm": ModelConfig(name="linear_svm"),
    "nu_svm_linear": ModelConfig(name="nu_svm", parameters={"kernel": "linear"}),
    "nu_svm_rbf": ModelConfig(name="nu_svm", parameters={"kernel": "rbf"}),
    "rbf_svm": ModelConfig(name="rbf_svm"),
    "decision_tree": ModelConfig(name="decision_tree"),
    "knn_3": ModelConfig(name="knn", parameters={"n_neighbors": 3}),
    "knn_5": ModelConfig(name="knn", parameters={"n_neighbors": 5}),
}


from experiment_settings import read_settings

_local_batch = read_settings().get("batch", {})
if "feature_groups" in _local_batch:
    FEATURE_GROUPS = _local_batch["feature_groups"]
if "models" in _local_batch:
    MODEL_VARIANTS = {key: ModelConfig(**value) for key, value in _local_batch["models"].items()}
