"""Fold 1 Train만 사용해 증강 전후 시계열과 특징 변화표를 저장합니다."""
from dataclasses import asdict
from datetime import datetime
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from features.config import FEATURE_CONFIG, FEATURE_NAMES
from features.episode import resolve_episode_hand
from features.extractor import extract_episode_features
from .config import read_augmentation
from .transforms import augment_frame
from .storage import timeseries_directory
from .time_warp import plot_comparison
from .randomness import copy_rng, episode_key


def main():
    config = read_augmentation()
    from experiment.dataset import read_dataset_config
    dataset = read_dataset_config()
    baseline = dataset.output_path
    root = (baseline.parent if baseline.name == 'baseline' else baseline) / 'analysis'
    output = root/'augmentation_preview'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    output.mkdir(parents=True)
    train = pd.read_csv(dataset.split_path/'fold_1/train.csv')
    audit = []; plotted = set()
    with timeseries_directory(output, config.save_timeseries) as series_dir:
        for row_index, row in enumerate(train.to_dict(orient="records")):
            original = pd.read_csv(row["path"])
            episode_config = resolve_episode_hand(Path(row["path"]), FEATURE_CONFIG)
            before = extract_episode_features(Path(row["path"]), episode_config, feature_names=FEATURE_NAMES)
            identity = episode_key(row["path"])
            used_plans = set()
            for copy in range(config.copies_per_original):
                rng, entropy = copy_rng(config.seed, identity, copy + 1)
                augmented = (augment_frame(original, episode_config, config, rng, used_plans)
                             if config.method == 'local_time_warp'
                             else augment_frame(original, episode_config, config, rng))
                path = series_dir / f'{row_index+1:04d}_label{int(row["label"])}_{Path(row["path"]).stem}_aug{copy+1:03d}.csv'
                augmented.to_csv(path,index=False,mode='x')
                after = extract_episode_features(path, episode_config, feature_names=FEATURE_NAMES)
                audit.append({'source_path':row["path"],'augmented_path':path.relative_to(output).as_posix() if config.save_timeseries else None,'label':row["label"],'copy':copy+1,
                              'episode_identity': identity, 'seed_entropy': json.dumps(entropy),
                              **({'duration_increase_seconds': augmented.attrs['duration_increase_seconds'],
                                  'plan_retries': augmented.attrs['plan_attempt']}
                                 if config.method == 'local_time_warp' else {}),
                              **({'local_time_warp': json.dumps(augmented.attrs['local_time_warp'])}
                                 if config.method == 'local_time_warp' else {}),
                              **{f'original__{n}':before[n] for n in FEATURE_NAMES},
                              **{f'augmented__{n}':after[n] for n in FEATURE_NAMES},
                              **{f'delta__{n}':after[n]-before[n] for n in FEATURE_NAMES}})
                if row["label"] not in plotted:
                    plotted.add(row["label"])
                    if config.method == 'local_time_warp':
                        for source in ('action', 'state'):
                            canonical = f'{source}.{episode_config.side}_{episode_config.wrist_joint_suffixes[0]}'
                            column = episode_config.column_mapping.get(canonical, canonical)
                            figure = plot_comparison(original, augmented, episode_config.timestamp_column,
                                                     episode_config.timestamp_scale_to_seconds, column)
                            figure.savefig(output / f'label_{row["label"]}_{source}_preview.png', dpi=150)
                        continue
                    times=original[FEATURE_CONFIG.timestamp_column]*FEATURE_CONFIG.timestamp_scale_to_seconds
                    suffixes = ['wr_y', 'el_p'] + ([FEATURE_CONFIG.finger_joint_suffixes[0]] if config.include_fingers else [])
                    fig,axes=plt.subplots(len(suffixes),1,figsize=(11,3.5*len(suffixes)),layout='constrained')
                    for ax,suffix in zip(axes,suffixes):
                        canonical=episode_config.column_name(suffix)
                        col=FEATURE_CONFIG.column_mapping.get(canonical,canonical)
                        ax.plot(times,original[col],label='original',lw=1.5)
                        ax.plot(times,augmented[col],label='augmented',ls='--',lw=1)
                        ax.set_ylabel(col+' (rad)');ax.set_xlabel('Time (s)');ax.legend();ax.grid(alpha=.2)
                    fig.suptitle(('Failure' if row["label"]==0 else 'Success')+' / '+Path(row["path"]).name+' / Fold 1 Train')
                    fig.savefig(str(output/f'label_{row["label"]}_preview.png'),dpi=150);plt.close(fig)
    pd.DataFrame(audit).to_csv(output/'feature_changes.csv',index=False)
    (output/'augmentation_config.json').write_text(json.dumps(asdict(config),indent=2))
    print('Preview (Fold 1 Train only; no training, no Test):',output)

if __name__=='__main__':
    main()
