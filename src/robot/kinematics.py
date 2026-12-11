"""URDF 순기구학. 위치 m, 관절각 rad, reference_link의 좌표로 반환합니다."""
from pathlib import Path
import numpy as np
from .joints import URDF_PATH, load_joint_info


def axis_rotation(axis, angle):
    axis = np.asarray(axis, dtype=float)
    norm = np.linalg.norm(axis)
    if not np.isfinite(norm) or norm == 0:
        raise ValueError('URDF 회전축은 유한하고 길이가 양수여야 합니다.')
    x, y, z = axis / norm
    skew = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle)*skew + (1-np.cos(angle))*(skew@skew)


def forward_transforms(joint_values, target_link, *, reference_link='torso_link', urdf_path=URDF_PATH):
    """joint_values={URDF 관절 이름: 길이 T 배열}. 경로의 가동 관절값을 모두 요구합니다."""
    joints = load_joint_info(Path(urdf_path))
    child_map = {joint.child_link: joint for joint in joints.values()}
    chain = []; link = target_link; seen = set()
    while link != reference_link:
        if link in seen or link not in child_map:
            raise ValueError(f'{reference_link}에서 {target_link}로 연결되는 URDF 경로가 없습니다.')
        seen.add(link);joint = child_map[link];chain.append(joint);link = joint.parent_link
    chain.reverse()
    arrays = {name: np.asarray(value, dtype=float) for name,value in joint_values.items()}
    if not arrays:
        raise ValueError('FK에는 관절 시계열이 필요합니다.')
    first = next(iter(arrays.values()))
    if first.ndim != 1 or first.size == 0:
        raise ValueError('FK 관절값은 비어 있지 않은 1차원 배열이어야 합니다.')
    count = len(first)
    if any(v.shape != (count,) or not np.isfinite(v).all() for v in arrays.values()):
        raise ValueError('FK 관절값은 같은 길이의 유한한 배열이어야 합니다.')
    transform = np.repeat(np.eye(4)[None],count,axis=0)
    for joint in chain:
        origin = np.eye(4);origin[:3,3] = joint.origin_xyz
        roll,pitch,yaw = joint.origin_rpy
        origin[:3,:3] = axis_rotation((0,0,1),yaw) @ axis_rotation((0,1,0),pitch) @ axis_rotation((1,0,0),roll)
        transform = transform @ origin
        if joint.joint_type == 'fixed':
            continue
        if joint.name not in arrays:
            raise ValueError(f'FK 관절값이 없습니다: {joint.name}')
        motion = np.repeat(np.eye(4)[None],count,axis=0)
        if joint.joint_type in ('revolute','continuous'):
            motion[:,:3,:3] = np.array([axis_rotation(joint.axis,angle) for angle in arrays[joint.name]])
        elif joint.joint_type == 'prismatic':
            axis = np.asarray(joint.axis,dtype=float);axis /= np.linalg.norm(axis)
            motion[:,:3,3] = arrays[joint.name][:,None]*axis
        else:
            raise ValueError(f'지원하지 않는 FK 관절 종류: {joint.joint_type}')
        transform = transform @ motion
    return transform


def forward_positions(joint_values, target_link, *, reference_link='torso_link', urdf_path=URDF_PATH):
    """지정한 링크의 몸통 기준 위치를 반환합니다."""
    return forward_transforms(joint_values, target_link, reference_link=reference_link,
                              urdf_path=urdf_path)[:, :3, 3]
