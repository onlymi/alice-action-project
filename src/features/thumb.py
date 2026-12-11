"""엄지 굽힘(hand_thumb_p)의 초기 개방·되돌림·상대 완료 시각."""
import numpy as np
from .events import calculate_opening_progress

THUMB_FEATURES = {'thumb_initial_opening_duration_s', 'thumb_opening_max_reversal',
                  'thumb_completion_delay_s', 'post_opening_thumb_max_reversal'}


def first_held_completion(times, progress, threshold, hold):
    candidate = None
    for time,value in zip(times,progress):
        if value < threshold:
            candidate = None
        elif candidate is None:
            candidate = float(time)
        if candidate is not None and time-candidate+1e-9 >= hold:
            return candidate
    raise ValueError('손가락의 개방 완료 유지 조건을 확인할 수 없습니다.')


def thumb_features(opening_episode, opening_config, start, complete, names):
    suffixes = opening_config.finger_joint_suffixes
    if 'hand_thumb_p' not in suffixes:
        raise ValueError('엄지 특징은 개방 검출용 finger_joint_suffixes에 hand_thumb_p가 필요합니다.')
    times = opening_episode.timestamps
    progress = calculate_opening_progress(
        opening_episode.get_positions(opening_config.finger_columns), opening_config)
    thumb = progress[:,suffixes.index('hand_thumb_p')]
    mask = (times>=start-1e-9)&(times<=complete+1e-9)
    t = times[mask];r = thumb[mask]
    if not len(t):
        raise ValueError('엄지 분석에 필요한 개방 구간 샘플이 없습니다.')
    result = {}
    if 'thumb_initial_opening_duration_s' in names:
        starts = np.flatnonzero(r>opening_config.opening_start_ratio)
        if not len(starts):
            raise ValueError('엄지 초기 개방 시작 기준을 넘은 샘플이 없습니다.')
        i = starts[0]
        ends = np.flatnonzero(r[i:]>=opening_config.opening_complete_ratio)
        if not len(ends):
            raise ValueError('엄지 초기 개방 완료 기준을 넘은 샘플이 없습니다.')
        result['thumb_initial_opening_duration_s'] = float(t[i+ends[0]]-t[i])
    if 'thumb_opening_max_reversal' in names:
        result['thumb_opening_max_reversal'] = float(np.max(np.maximum.accumulate(r)-r))
    if 'post_opening_thumb_max_reversal' in names:
        end = complete + opening_config.post_opening_window_seconds
        if end > times[-1] + 1e-9:
            raise ValueError('엄지 완료 후 되닫힘의 관찰 구간 전체가 에피소드 안에 있어야 합니다.')
        interior = thumb[(times > complete) & (times < end)]
        post_progress = np.concatenate((
            [np.interp(complete, times, thumb)], interior, [np.interp(end, times, thumb)],
        ))
        result['post_opening_thumb_max_reversal'] = float(
            np.max(np.maximum.accumulate(post_progress) - post_progress)
        )
    if 'thumb_completion_delay_s' in names:
        others = [j for j,s in enumerate(suffixes) if s!='hand_thumb_p']
        if not others:
            raise ValueError('엄지 상대 완료 시각은 다른 개방 검출 손가락이 필요합니다.')
        # 공통 완료의 유지 확인에 필요한 첫 샘플까지만 사용합니다.
        stop = min(len(times),np.searchsorted(times,complete+opening_config.opening_hold_seconds-1e-9)+1)
        active = (times[:stop]>=start-1e-9)
        completions = [first_held_completion(times[:stop][active], progress[:stop,j][active],
                       opening_config.opening_complete_ratio, opening_config.opening_hold_seconds)
                       for j in range(len(suffixes))]
        result['thumb_completion_delay_s'] = float(completions[suffixes.index('hand_thumb_p')]
                                                  - np.mean([completions[j] for j in others]))
    return result
