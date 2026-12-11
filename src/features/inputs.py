"""입력 종류별 학습 특징 이름을 결정합니다."""

SOURCES = ("state", "action")
SOURCE_PREFIXES = tuple(source + "__" for source in SOURCES)
SHARED_FEATURES = {
    "opening_duration_s",
    "approach_tracking_error_std",
    "tracking_error_mae",
    "tracking_error_max_abs",
    "pre_opening_tracking_error_mae",
    "pre_opening_tracking_error_max_abs",
    "pre_opening_tracking_error_slope",
}


def is_shared_feature(name):
    return name in SHARED_FEATURES or name.startswith("stage_duration_s__")


def active_motion_feature_names(names, source):
    if source != "both":
        return tuple(names)
    outputs = []
    for name in names:
        selected_source, base_name = split_motion_feature_name(name)
        if selected_source is not None:
            if not base_name or split_motion_feature_name(base_name)[0] or is_shared_feature(base_name):
                raise ValueError(f"{name}: 관절 입력에 따라 달라지는 특징에만 입력 접두사를 붙일 수 있습니다.")
            outputs.append(name)
        elif is_shared_feature(name):
            outputs.append(name)
        else:
            outputs.extend(prefix + name for prefix in SOURCE_PREFIXES)
    return tuple(outputs)


def split_motion_feature_name(name):
    for source, prefix in zip(SOURCES, SOURCE_PREFIXES):
        if name.startswith(prefix):
            return source, name.removeprefix(prefix)
    return None, name


def single_source_motion_feature_names(names, source):
    base_names = []
    for name in names:
        selected_source, base_name = split_motion_feature_name(name)
        if selected_source is not None:
            if selected_source != source:
                raise ValueError(f'{name}: source="{source}"와 입력이 다릅니다. 두 입력을 쓰려면 source="both"를 지정하세요.')
            if not base_name or split_motion_feature_name(base_name)[0] or is_shared_feature(base_name):
                raise ValueError(f"{name}: 관절 입력에 따라 달라지는 특징에만 입력 접두사를 붙일 수 있습니다.")
        base_names.append(base_name)
    return tuple(base_names)
