"""Data1 전체 조합의 고정된 조건."""

from dataclasses import dataclass
from itertools import product

from augmentation.config import AugmentationConfig
from models import ModelConfig

GROUP_1 = (
    "pre_opening_arm_speed",
    "pre_opening_mean_finger_speed",
    "tracking_error_mae",
    "post_opening_wrist_speed",
    "post_opening_arm_speed",
)
GROUP_2 = (
    "approach_tracking_error_std",
    "grasp_lift_thumb_finger_gap_mean",
    "lift_hand_closure_slope",
    "post_release_palm_angular_speed_max",
    "transport_palm_y_velocity_mean",
)
FEATURE_GROUPS = {"group1": GROUP_1, "group2": GROUP_2, "group3": GROUP_1 + GROUP_2}
MODELS = {
    "logistic_regression_l2": ModelConfig(
        name="logistic_regression",
        parameters={
            "C": 1.0,
            "solver": "lbfgs",
            "l1_ratio": 0.0,
            "max_iter": 5000,
            "class_weight": None,
            "random_state": 42,
        },
    ),
    "rbf_svm": ModelConfig(
        name="rbf_svm",
        parameters={"C": 1.0, "gamma": "scale", "random_state": 42},
    ),
}
SEEDS = (42, 43, 44)
AUGMENTATION_CONDITIONS = (("none", 0),) + tuple(
    product(("jittering", "smooth", "local_time_warp"), (1, 3, 5))
)


@dataclass(frozen=True)
class Condition:
    seed: int
    feature_group: str
    model: str
    method: str
    copies: int

    def __post_init__(self):
        if self.seed not in SEEDS:
            raise ValueError("허용되지 않은 split seed입니다.")
        if self.feature_group not in FEATURE_GROUPS or self.model not in MODELS:
            raise ValueError("허용되지 않은 특징 그룹 또는 모델입니다.")
        if (self.method, self.copies) not in AUGMENTATION_CONDITIONS:
            raise ValueError("허용되지 않은 증강 조건입니다.")

    @property
    def key(self):
        return f"{self.feature_group}/{self.model}/{self.method}_{self.copies}"

    @property
    def features(self):
        return FEATURE_GROUPS[self.feature_group]

    @property
    def model_config(self):
        return MODELS[self.model]

    @property
    def augmentation(self):
        if self.copies == 0:
            return AugmentationConfig(enabled=False, save_timeseries=True, seed=42)
        return AugmentationConfig(
            enabled=True,
            method=self.method,
            copies_per_original=self.copies,
            amplitude_rad=0.05 if self.method == "smooth" else 0.005,
            knot_spacing_seconds=0.5,
            include_fingers=False,
            save_timeseries=True,
            seed=42,
            warp_segments_range=(1, 1),
            warp_rows_range=(1, 3),
            max_gap_seconds=None,
        )


def all_conditions():
    return tuple(
        Condition(seed, group, model, method, copies)
        for seed, group, model, (method, copies)
        in product(SEEDS, FEATURE_GROUPS, MODELS, AUGMENTATION_CONDITIONS)
    )
