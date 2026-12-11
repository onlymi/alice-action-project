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


def main():
    config = read_augmentation()
    from experiment.dataset import read_dataset_config
    dataset = read_dataset_config()
    baseline = dataset.output_path
    root = (baseline.parent if baseline.name == 'baseline' else baseline) / 'analysis'
    output = root/'augmentation_preview'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    output.mkdir(parents=True)
    train = pd.read_csv(dataset.split_path/'fold_1/train.csv')
    rng = np.random.default_rng(np.random.SeedSequence([config.seed, 1]))
    audit = []; plotted = set()
    with timeseries_directory(output, config.save_timeseries) as series_dir:
        for row_index, row in enumerate(train.to_dict(orient="records")):
            original = pd.read_csv(row["path"])
            episode_config = resolve_episode_hand(Path(row["path"]), FEATURE_CONFIG)
            before = extract_episode_features(Path(row["path"]), episode_config, feature_names=FEATURE_NAMES)
            for copy in range(config.copies_per_original):
                augmented = augment_frame(original, episode_config, config, rng)
                path = series_dir / f'{row_index+1:04d}_label{int(row["label"])}_{Path(row["path"]).stem}_aug{copy+1:03d}.csv'
                augmented.to_csv(path,index=False,mode='x')
                after = extract_episode_features(path, episode_config, feature_names=FEATURE_NAMES)
                audit.append({'source_path':row["path"],'augmented_path':path.relative_to(output).as_posix() if config.save_timeseries else None,'label':row["label"],'copy':copy+1,
                              **{f'original__{n}':before[n] for n in FEATURE_NAMES},
                              **{f'augmented__{n}':after[n] for n in FEATURE_NAMES},
                              **{f'delta__{n}':after[n]-before[n] for n in FEATURE_NAMES}})
                if row["label"] not in plotted:
                    plotted.add(row["label"])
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
