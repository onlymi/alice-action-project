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
