"""보고서에서 사용하는 특징 의미와 실제 관찰 구간 설명."""

from .inputs import split_motion_feature_name


def describe_feature(name, config):
    phase_descriptions = {'approach_tracking_error_std': '접근 단계 팔 7관절 action-state L2 오차의 표준편차, rad', 'grasp_lift_thumb_finger_gap_mean': '잡기·들기에서 (엄지 2관절 절댓값 평균) − (네 손가락 절댓값 평균)의 샘플 평균. 차이의 부호 유지, 엄지 평균이 작으면 음수, rad', 'lift_hand_closure_slope': '들기 단계 여섯 손가락 관절 절댓값 평균의 시간 회귀 기울기, rad/s', 'post_release_palm_angular_speed_max': '닫힘 기반 release 후 손바닥 회전 각속력 최대, rad/s', 'transport_palm_y_velocity_mean': 'carry_right 단계 몸통 기준 손바닥 Y 속도의 평균, m/s', 'grasp_max_hand_closure': '검지·중지·약지·소지·엄지 회전·엄지 굽힘 절댓값 평균의 파지 시작부터 개방 시작 전까지 최댓값, rad'}
    if config.get('phase_segmentation_mode') == 'time_based':
        phase_descriptions['post_release_palm_angular_speed_max'] = '선택한 공통 개방 완료 후 설정 구간의 손바닥 최단 회전 각속력 최대, rad/s'
        phase_descriptions['transport_palm_y_velocity_mean'] = '초 기반 잡기 유지 종료부터 선택 개방 시작 전까지 몸통 기준 손바닥 Y 속도의 샘플 평균, m/s. 들기·수평 이송·개방 전 하강 포함'
        phase_descriptions = {key: '실제 초 기반 단계(정규화 손 닫힘 사용). '+value for key,value in phase_descriptions.items()}
    source, name = split_motion_feature_name(name)
    if source and name in phase_descriptions:
        return f'{source} 입력에서 자동 추정한 단계 사용. {phase_descriptions[name]}'
    if source:
        opening_source = 'state' if config.get('source') == 'both' else source
        return f'{source} 입력, {opening_source}에서 검출한 개방 시각 사용. {describe_feature(name, config)}'

    if name in phase_descriptions:
        return phase_descriptions[name]
    palm_descriptions = {
        'opening_palm_path_efficiency': f'개방 중 손바닥 3D 순변위/누적 공간 이동거리. 경계 위치 선형 보간, 무차원 0~1. 누적 거리가 palm_path_min_travel_m={config.get("palm_path_min_travel_m")}m 이하이면 0 반환(정지와 왕복의 0을 구별하지 않음).',
        'opening_finger_progress_dispersion_mean': '공통 개방 구간에서 설정된 손가락 진행도들의 모집단 표준편차(ddof=0)를 시각별 계산 후 실제 시간으로 사다리꼴 적분/개방 시간. 경계 진행도 선형 보간, 클리핑 없음, 무차원.',
        'post_opening_palm_tilt_range_rad': f'개방 완료 후 {config.get("post_opening_window_seconds")}초의 손바닥 로컬 +{config.get("palm_tilt_axis")} 축 기울기 최대−최소, rad. 기록 샘플과 양끝 사용, 끝점 회전은 최단 회전 Slerp 보간.',
        'opening_start_palm_tilt_rad': f'개방 시작 시 손바닥 로컬 +{config.get("palm_tilt_axis")} 축과 torso_link +Z축 사이 각도. 0~π rad, 물병 기울기가 아님.',
        'opening_palm_tilt_change_rad': '손바닥 기준 축의 몸통 수직축에 대한 기울기 완료값−시작값. 부호 유지, rad.',
        'opening_palm_vertical_velocity_mean': '개방 완료 손바닥 Z−시작 Z를 개방 시간으로 나눈 평균 수직 속도. 양수 상승, 음수 하강, m/s.',
        'post_opening_palm_horizontal_displacement_m': f'개방 완료 후 {config.get("post_opening_window_seconds")}초의 손바닥 XY 끝점 순변위 크기. 누적 이동거리 아님, m.',
        'opening_finger_midpoint_spread_s': '검출용 손가락별 진행도 0.5 최초 상승 통과 시각의 최대−최소. 시작 직전 샘플~공통 완료, 선형 보간, 재통과 무시, 초.',
        'palm_motion_onset_detected': '관찰 구간에서 정지 후 유지 조건을 만족하는 손바닥 재이동 시작이 검출되면 1, 미검출이면 0. 상대 시각과 함께 사용, 무차원.',
        'palm_motion_onset_relative_to_opening_complete_s': f'개방 전후 관찰 구간에서 정지를 관측한 뒤 손바닥 공간 속력이 {config.get("palm_motion_speed_threshold_m_s")}m/s를 {config.get("palm_motion_hold_seconds")}초 이상 초과한 최초 구간 시작−개방 완료. 미검출 시 0으로 채움. 검출 여부와 함께 사용하며 음수면 완료 전 이동, 초.',
    }
    if name in palm_descriptions:
        return palm_descriptions[name]
    if name == 'pre_opening_low_wrist_motion_duration_s':
        return '개방 시작 직전 관찰 구간에서 손목이 높이 기준 이하이고 XY 속력이 기준 이상인 마지막 연속 구간의 길이(초). 검출 구간이 없으면 0초.'
    if name == 'pre_opening_low_wrist_motion_to_opening_delay_s':
        return '마지막 낮은 손목 수평 이동 구간 종료부터 개방 시작까지의 시간(초). 검출 구간이 없으면 -1.'
    if name == 'thumb_initial_opening_duration_s':
        return f'공통 개방 시작~완료 안에서 엄지 굽힘(hand_thumb_p)이 처음 시작 기준({config["opening_start_ratio"]})을 초과한 샘플부터 처음 완료 기준({config["opening_complete_ratio"]}) 이상인 샘플까지 시간. 유지 조건 없이 첫 도달, 보간 없음, 같은 샘플이면 0초.'
    if name == 'thumb_opening_max_reversal':
        return '공통 개방 시작~완료의 엄지 굽힘 진행도에서 max(이전까지 최고 진행도−현재 진행도). 누적 감소량 합이 아닌 최대 되돌림, 무차원, 진행도 클리핑 없음.'
    if name == 'post_opening_thumb_max_reversal':
        return f'공통 개방 완료부터 {config["post_opening_window_seconds"]}초 동안 엄지 굽힘 진행도의 최대 되닫힘 폭. 구간 내 이전 최고 진행도에서 현재 진행도를 뺀 값의 최대. 무차원, 구간 경계 선형 보간, 진행도 클리핑 없음.'
    if name == 'thumb_completion_delay_s':
        return f'공통 개방 시작 이후 엄지 굽힘의 최초 완료 유지 구간 시작 시각 − 다른 검출 손가락 최초 완료 유지 구간 시작 시각의 산술 평균. 기준 {config["opening_complete_ratio"]}, 유지 {config["opening_hold_seconds"]}초, 양수는 엄지가 늦음. 이후 되닫혀도 최초 유지 완료를 사용, 단위 초.'
    if name in ('opening_start_elbow_height_m', 'opening_start_wrist_height_m'):
        point = '팔꿈치(el_p 관절 원점)' if 'elbow' in name else '손목(wr_y 관절 원점)'
        return f'개방 시작 시 {point}의 URDF FK 위치. torso_link 기준 Z 성분, 단위 m. 바닥·상자 기준 아님; 몸통 움직임 미반영.'
    if name in ('opening_elbow_linear_speed_m_s', 'opening_wrist_linear_speed_m_s'):
        point = '팔꿈치' if 'elbow' in name else '손목'
        return f'개방 시작~완료 동안 torso_link 기준 {point} FK 위치의 구간별 유클리드 이동거리 합/시간. 경계 선형 보간, 단위 m/s. 샘플 간 공간 궤적을 직선 근사.'
    if name == 'opening_complete_wrist_height_m':
        return '개방 완료 시각의 손목(wr_y 관절 원점) FK 높이. torso_link 기준 Z 성분, 단위 m.'
    if name == 'opening_wrist_height_change_m':
        return 'torso_link 기준 손목의 개방 완료 높이에서 시작 높이를 뺀 값. 양수면 올라갔고 음수면 내려갔음. 단위 m.'
    if name.startswith('opening_mean_finger_progress_rate__'):
        return f'{name.removeprefix("opening_mean_finger_progress_rate__")}: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름.'
    if name == 'opening_mean_four_finger_progress_rate':
        return '공통 개방 시작~완료 동안 검지·중지·소지·약지의 순 개방 진행속도 산술 평균. 단위 1/s.'
    if name == 'opening_thumb_minus_four_finger_progress_rate':
        return '개방 중 엄지 굽힘의 순 개방 진행속도에서 검지·중지·소지·약지의 평균을 뺀 값. 양수면 엄지의 순 개방이 더 빠름. 단위 1/s.'
    unit = config['position_unit']
    pre = config['pre_opening_window_seconds']
    post = config['post_opening_window_seconds']
    group = {'wrist': '손목', 'arm': '팔', 'wrist_and_arm': '손목+팔'}[config['post_velocity_group']]
    before = f'개방 시작 직전 {pre}초'
    after = f'개방 완료 후 {post}초'
    if name.startswith(('post_opening_wrist_angle_change__', 'post_opening_wrist_angle_change_025s__')):
        prefix, joint = name.split('__', 1)
        seconds = 0.25 if prefix.endswith('_025s') else config.get('post_opening_wrist_angle_change_window_seconds', 0.25)
        return f'{joint} 손목 각도의 개방 완료 {seconds:g}초 후 값에서 완료 시점 값을 뺀 부호 있는 변화량. 끝점 선형 보간. 단위: {unit}.'
    if name.startswith(('opening_start_wrist_position__', 'opening_complete_wrist_position__')):
        prefix = 'opening_start_wrist_position__' if name.startswith('opening_start_') else 'opening_complete_wrist_position__'
        when = '시작' if name.startswith('opening_start_') else '완료'
        return f'개방 {when} 시각의 {name.removeprefix(prefix)} 손목 관절 위치. 부호 유지, 위치는 선형 보간. 단위: {unit}.'
    if name.startswith('opening_complete_finger_progress__'):
        return f'전체 손가락 개방 완료 유지 구간의 시작 시각에서 {name.removeprefix("opening_complete_finger_progress__")}의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음.'
    if name in ('opening_wrist_speed_iqr', 'opening_arm_speed_iqr'):
        part = '손목' if name == 'opening_wrist_speed_iqr' else '팔'
        return f'개방 시작~완료와 겹치는 기록 간격에서 {part} 관절별 절댓값 속력의 Q75−Q25를 계산한 뒤 관절 간 평균. 기록 간격은 동일 가중치. 단위: {unit}/s.'
    if name in ('opening_wrist_speed', 'opening_arm_speed'):
        part = '손목' if name == 'opening_wrist_speed' else '팔'
        return f'개방 시작~완료 동안 {part} 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: {unit}/s.'
    if name in ('post_opening_peak_wrist_speed', 'post_opening_peak_arm_speed'):
        part = '손목' if name == 'post_opening_peak_wrist_speed' else '팔'
        return f'개방 완료 후 {config.get("post_opening_peak_window_seconds")}초와 겹치는 기록 구간에서 {part} 모든 관절의 최대 절댓값 속력. 샘플 간 차분 근사, 단위: {unit}/s.'
    if name.startswith('pre_opening_mean_finger_position__'):
        suffix = name.removeprefix('pre_opening_mean_finger_position__')
        return f'{before}, {suffix} 관절 위치를 시간에 대해 적분한 뒤 관찰 시간으로 나눈 평균 위치. 경계는 선형 보간하며 부호를 유지합니다. 단위: {unit}.'
    if name.startswith('pre_opening_mean_finger_speed__'):
        suffix = name.removeprefix('pre_opening_mean_finger_speed__')
        return f'{before}, {suffix} 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: {unit}/s.'
    if name == 'pre_opening_mean_finger_speed':
        suffixes = config['finger_joint_suffixes']
        return f'{before}, 설정된 손가락 {len(suffixes)}개({", ".join(suffixes)})의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: {unit}/s.'
    for kind, rule in (
        ('mean', '관절별 시간 가중 평균 절댓값 각가속도의 관절 간 평균'),
        ('max', '해당 관절과 시간 구간 전체에서 최대 절댓값 각가속도'),
    ):
        prefix = f'pre_opening_{kind}_abs_acceleration__'
        if name.startswith(prefix):
            part = name.removeprefix(prefix)
            return f'{before}에 완전히 포함된 기록 간격의 중점 속도를 차분. {part}: {rule}. 단위: {unit}/s².'
    descriptions = {
        'opening_duration_s': '개방 완료 시각 − 시작 시각. 단위: 초.',
        'post_opening_wrist_speed': f'{after}, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: {unit}/s.',
        'post_opening_arm_speed': f'{after}, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: {unit}/s.',
        'post_opening_joint_speed': f'{after}, {group} 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: {unit}/s.',
        'pre_opening_joint_speed': f'{before}, {group} 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: {unit}/s.',
        'pre_opening_wrist_speed': f'{before}, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: {unit}/s.',
        'pre_opening_arm_speed': f'{before}, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: {unit}/s.',
        'post_opening_max_joint_speed': f'{after}, {group}의 모든 구간·관절 중 최대 절댓값 속력. 단위: {unit}/s.',
        'post_opening_joint_travel': f'{after}, {group} 관절별 누적 절대 이동량의 관절 간 평균. 단위: {unit}. 같은 부위 평균 속력 × 관찰 길이와 동일.',
        'finger_completion_spread_s': '손가락별 완료 유지 조건을 만족한 최초 시각의 최대 − 최소. 단위: 초.',
        'opening_progress_reversal': '개방 시작~완료 사이 손가락별 진행도 감소량 합계의 평균. 무차원.',
        'pre_opening_still_duration_s': f'에피소드 시작~개방 시작 범위에서, 개방 직전 {group}의 모든 관절이 정지 속력 기준 이하로 연속 유지된 시간. pre 창 길이로 제한하지 않음. 단위: 초.',
        'post_opening_mean_abs_acceleration': f'{after}에 완전히 포함되는 구간 속도를 중점에 배치하여 차분. {group} 관절별 시간 가중 평균 절댓값 가속도의 평균. 단위: {unit}/s².',
        'post_opening_max_abs_acceleration': f'{after}에 완전히 포함되는 구간 속도의 중점 차분으로 구한 {group} 최대 절댓값 가속도. 단위: {unit}/s².',
        'tracking_error_mae': f'개방 시작~완료 샘플에서 {group}의 action − state 절댓값 평균. 단위: {unit}.',
        'tracking_error_max_abs': f'개방 시작~완료 샘플에서 {group}의 action − state 최대 절댓값. 단위: {unit}.',
        'pre_opening_tracking_error_slope': f'{before}의 {group} action−state L2 오차 크기에 대한 실제 초 기준 최소제곱 회귀 기울기. 샘플 동일 가중치, 개방 시작 샘플 제외, 양수 증가·음수 감소. 단위: {unit}/s.',
        'pre_opening_tracking_error_mae': f'{before}의 {group} action − state 절댓값을 샘플과 관절에 대해 동일 가중치로 평균. 개방 시작 샘플 제외. 단위: {unit}.',
        'pre_opening_tracking_error_max_abs': f'{before}의 {group} action − state 절댓값 중 전체 샘플·관절의 최댓값. 개방 시작 샘플 제외. 단위: {unit}.',
        'opening_joint_velocity_std': f'{before}~{after}, {group} 관절별 부호 있는 속도의 시간 가중 표준편차 평균. 단위: {unit}/s.',
    }
    if name.startswith('stage_duration_s__'):
        stage = name.removeprefix('stage_duration_s__')
        return f'단계 주석 컬럼 {config["stage_column"]}에서 {stage}로 표시된 샘플부터 다음 샘플까지의 시간 합. 단위: 초.'
    return descriptions.get(name, '사용자 정의 특징: 추출 구현에서 계산 정의를 확인하세요.')
