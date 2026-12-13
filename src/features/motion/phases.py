"""제공된 손 닫힘·손바닥 FK 기반 휴리스틱 단계 추정."""
import numpy as np


def _smooth(values):
    if len(values) < 7:
        return values.copy()
    return np.convolve(np.pad(values, (3, 3), mode="edge"),
                       np.ones(7) / 7, mode="valid")


def _edge(values, threshold, start, persist, rising):
    for index in range(start, len(values) - persist):
        before = values[index] < threshold if rising else values[index] >= threshold
        after = values[index + 1:index + 1 + persist]
        valid = after >= threshold if rising else after < threshold
        if before and valid.all():
            return index + 1
    matches = np.flatnonzero(values[start:] >= threshold if rising else values[start:] < threshold)
    return start + int(matches[0]) if matches.size else (len(values) // 3 if rising else len(values) - 1)


def estimate_phases(palm, closure, times):
    count = len(times)
    if count < 12:
        return np.full(count, "other", dtype=object)
    y, z, closed = _smooth(palm[:, 1]), _smooth(palm[:, 2]), _smooth(closure)
    vy, vz = np.gradient(y, times), np.gradient(z, times)
    low, high = float(closed.min()), float(closed.max())
    names = np.array(["approach", "grasp", "lift", "carry_right", "place", "retreat"])
    if high - low < .001:
        peak = int(z.argmax())
        cuts = [count // 6, count // 3, peak, (peak + count) // 2, int(count * .85)]
        cuts = np.clip(cuts, 1, count - 1)
        cuts = np.maximum.accumulate(cuts - np.arange(5)) + np.arange(5)
        return names[np.searchsorted(cuts, np.arange(count), side="right")]
    hi, lo = low + .55 * (high - low), low + .25 * (high - low)
    persist = max(3, count // 80)
    grasp = _edge(closed, hi, 0, persist, True)
    release = _edge(closed, lo, min(count - 2, grasp + max(8, count // 20)), persist, False)
    if release <= grasp + 5:
        release = min(count - 1, int(grasp + .55 * (count - grasp)))
    peak = grasp + int(z[grasp:max(grasp + 1, release)].argmax())
    peak = int(np.clip(peak, grasp + 1, release))
    threshold = z[peak] - max(.02, .20 * abs(z[peak] - z[grasp]))
    candidates = np.flatnonzero((z[peak:release + 1] <= threshold) & (vz[peak:release + 1] < 0))
    place = peak + int(candidates[0]) if candidates.size else release
    grasp_end = int(np.clip(grasp + max(6, int(.04 * count)), grasp + 1, peak))
    candidates = np.flatnonzero((closed[release:count - 1] <= hi) & (vy[release:count - 1] > .01))
    retreat = release + int(candidates[0]) if candidates.size else min(count - 1, release + max(3, (count - release) // 3))
    if retreat <= place:
        retreat = min(count - 1, place + max(3, (count - place) // 4))
    if retreat <= release and release < count - 1:
        retreat = max(retreat, min(count - 1, release + max(2, (count - release) // 5)))
    grasp = int(np.clip(grasp, 1, count - 6))
    grasp_end = int(np.clip(grasp_end, grasp + 1, count - 5))
    peak = int(np.clip(peak, grasp_end + 1, count - 4))
    place = int(np.clip(place, peak, count - 3))
    retreat = int(np.clip(retreat, place + 1, count - 1))
    if place == peak and place < count - 3:
        place = min(place + 1, retreat - 1)
    return names[np.searchsorted([grasp, grasp_end, peak, place, retreat], np.arange(count), side="right")]


def smooth_seconds(values, times, width):
    """선형 보간한 신호를 실제 시간폭으로 평균합니다. 범위 밖을 0으로 채우지 않습니다."""
    values, times = np.asarray(values, float), np.asarray(times, float)
    left, right = np.maximum(times[0], times-width/2), np.minimum(times[-1], times+width/2)
    area = np.r_[0., np.cumsum((values[:-1]+values[1:])*.5*np.diff(times))]
    def integral(points):
        indices = np.clip(np.searchsorted(times, points, side='right')-1, 0, len(times)-2)
        dt = points-times[indices]
        slope = (values[indices+1]-values[indices])/np.diff(times)[indices]
        return area[indices]+values[indices]*dt+.5*slope*dt**2
    return (integral(right)-integral(left))/(right-left)


def estimate_time_phases(palm, closure, times, opening_start, opening_complete, *,
                         smoothing_seconds, grasp_hold_seconds, transition_hold_seconds):
    """선택한 개방 전 손 닫힘 시작과 높이 변화로 초 기반 단계를 만듭니다."""
    times, palm, closure = np.asarray(times, float), np.asarray(palm, float), np.asarray(closure, float)
    if len(times) < 4 or not np.isfinite(times).all() or np.any(np.diff(times) <= 0):
        raise ValueError('초 기반 단계 검출에는 증가하는 실제 timestamp가 4개 이상 필요합니다.')
    if not times[0] < opening_start < opening_complete <= times[-1]:
        raise ValueError('초 기반 단계 검출의 개방 경계가 잘못되었습니다.')
    closed = smooth_seconds(closure, times, smoothing_seconds)
    z = smooth_seconds(palm[:, 2], times, smoothing_seconds)
    low, high = float(closed.min()), float(closed.max())
    if high-low < .001:
        raise ValueError('손 닫힘 변화가 작아 초 기반 단계를 검출할 수 없습니다.')
    threshold = low+.25*(high-low)
    candidates = []
    for index in np.flatnonzero((closed[:-1]<threshold)&(closed[1:]>=threshold))+1:
        end = int(np.searchsorted(times, times[index]+transition_hold_seconds-1e-9))
        if end < len(times) and times[index] < opening_start and times[end] <= opening_start and np.all(closed[index:end+1]>=threshold):
            candidates.append(int(index))
    if not candidates:
        raise ValueError('선택한 개방 전에 유지 조건을 만족하는 손 닫힘 시작을 찾지 못했습니다.')
    grasp = candidates[-1]
    grasp_end = int(np.searchsorted(times, times[grasp]+grasp_hold_seconds-1e-9))
    release = int(np.searchsorted(times, opening_start))
    if grasp_end >= release:
        raise ValueError('잡기 유지 이후부터 개방 전까지 들기 단계를 관찰할 시간이 부족합니다.')
    peak = grasp_end+int(np.argmax(z[grasp_end:release]))
    # 최고점 샘플까지 들기에 포함하며 최소 샘플 수를 맞추려고 구간을 늘리지 않습니다.
    lift_end = peak+1
    drop = z[peak]-max(.02,.20*abs(z[peak]-z[grasp]))
    vz = np.gradient(z,times)
    descents = np.flatnonzero((z[lift_end:release]<=drop)&(vz[lift_end:release]<0))
    place = lift_end+int(descents[0]) if descents.size else release
    retreat = int(np.searchsorted(times, opening_complete, side='right'))
    names = np.array(['approach','grasp','lift','carry_right','place','retreat'])
    return names[np.searchsorted([grasp,grasp_end,lift_end,place,retreat],np.arange(len(times)),side='right')]
