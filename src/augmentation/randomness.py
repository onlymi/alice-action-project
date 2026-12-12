"""Stable per-episode, per-copy random streams."""
import hashlib

import numpy as np

from experiment.paths import PROJECT_ROOT, episode_identity_path


def episode_key(path):
    identity = episode_identity_path(path)
    if identity.is_relative_to(PROJECT_ROOT):
        return identity.relative_to(PROJECT_ROOT).as_posix()
    return identity.as_posix()


def copy_rng(seed, identity, copy_number):
    digest = hashlib.sha256(identity.encode('utf-8')).digest()
    words = [int.from_bytes(digest[i:i + 4], 'big') for i in range(0, len(digest), 4)]
    entropy = [seed, *words, copy_number]
    return np.random.default_rng(np.random.SeedSequence(entropy)), entropy
