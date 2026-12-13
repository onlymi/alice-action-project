"""실행 시점에 저장한 설정으로 비교 보고서의 재현 정보를 구성합니다."""
import json

from features.descriptions import describe_feature
from robot.joints import JOINT_SUFFIXES


def json_block(value):
    return ['```json', json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), '```', '']


def configuration_sections(snapshot):
    config = snapshot['feature_config']
    groups = snapshot['feature_groups']
    working_hand = config.get('hand') == 'auto'
    joint_count = len(config.get('statistics_joint_suffixes', JOINT_SUFFIXES))
    source_count = 2 if config.get('source') == 'both' else 1
    side_count = 1 if working_hand else 2
    stats_count = 4 * joint_count * source_count * side_count
    lines = ['## 특징 그룹과 특징 설명', '', '| 그룹 | 입력 특징 (순서대로) |', '|---|---|']
    for name, features in groups.items():
        lines.append(f'| {name} | ' + ', '.join(f'`{f}`' for f in features) + ' |' if tuple(features) != ('statistics',) else f'| {name} | 통계 특징 {stats_count}개 |')
    lines += ['', '| 특징 | 계산 의미·구간·단위 |', '|---|---|']
    for name in dict.fromkeys(f for features in groups.values() for f in features):
        if name != "statistics":
            lines.append(f'| `{name}` | {describe_feature(name, config)} |')
    if any(tuple(features) == ("statistics",) for features in groups.values()):
        joint_scope = '에피소드별 작업 손의 설정 관절' if working_hand else '설정된 좌우 관절'
        lines += ['', f'통계 특징은 선택한 입력 종류 각각의 {joint_scope}에서 에피소드 전체 mean·std·min·max를 계산합니다. std는 ddof=0입니다.']
    lines += ['', '## 특징 계산 기준 (실제 적용값)', '',
              '아래 값은 실행 시작 시 저장한 공통 설정입니다. 선택한 특징에 관련된 항목만 계산에 사용합니다.', '',
              '| 설정 | 값 |', '|---|---|']
    for key, value in config.items():
        encoded = json.dumps(value, ensure_ascii=False).replace('|', '&#124;')
        lines.append(f'| `{key}` | `{encoded}` |')
    lines += ['', '개방 진행도 = (현재 위치 − 닫힘 기준) / (열림 기준 − 닫힘 기준). '
              f'모든 손가락의 진행도가 시작 기준 이하인 닫힘을 관측한 뒤 {"마지막 완료" if config.get("opening_event_selection") == "last" else "첫 완료"} 개방을 선택합니다. '
              '하나 이상이 시작 기준을 초과하면 시작, 모든 손가락이 완료 기준 이상으로 유지 시간을 만족하면 완료입니다. '
              '완료 시각은 유지 구간의 시작 샘플이며 시각을 보간하지 않습니다.', '',
              '단위는 설정에 기록된 값입니다. position_unit 표기 자체가 수집 데이터의 물리 단위를 검증하지는 않습니다.', '',
              '## 모델별 하이퍼파라미터 (실제 적용값)', '',
              '모든 조합은 StandardScaler와 분류기를 Fold의 Train에서만 학습합니다. '
              'requested_parameters는 명시한 값, resolved_parameters는 기본값을 포함한 전체 적용값입니다.', '']
    if config.get('opening_reference_mode') == 'episode_tail':
        lines += ['', '개방 보정은 각 에피소드의 닫힘 방향 분위수와 종료 전 고정 구간 중앙값을 사용합니다. '
                  '검출 손가락의 방향은 closed_at_upper를 따르며 실제 끝점은 개별 실행의 opening_reference_positions.csv에 기록합니다. '
                  '완전 열림이 아닌 종료 자세 기준이며, 종료 자세가 열림을 나타내는지 영상 대조가 필요합니다.', '']
    for name, metadata in snapshot['models'].items():
        lines += [f'### {name}', '', f'모델: `{metadata["name"]}` / 구현: `{metadata["estimator_class"]}` / scikit-learn: `{metadata["sklearn_version"]}`', '']
        lines += json_block({key: metadata[key] for key in ('requested_parameters', 'resolved_parameters')})
    if 'augmentation' in snapshot:
        lines += ['## Train 전용 증강 설정', '',
                  '증강이 활성화되면 각 Fold Train 원본에만 적용합니다. Valid는 원본으로 유지합니다.', '']
        lines += json_block(snapshot['augmentation'])
    if 'group_augmentation' in snapshot:
        lines += ['## 그룹별 실제 증강 설정', '',
                  '그룹별 enabled가 위 공통 enabled보다 우선합니다. 나머지 증강 파라미터는 공통값을 사용합니다.', '']
        for group, augmentation in snapshot['group_augmentation'].items():
            lines += [f'### {group}', '']
            lines += json_block(augmentation)
    return lines
