"""Fold 1 Train만 사용해 증강 전후 시계열과 특징 변화표를 저장합니다."""
from dataclasses import asdict
from datetime import datetime
import json
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from features.config import FEATURE_CONFIG, FEATURE_NAMES
from features.extractor import extract_episode_features
from experiment.paths import PROJECT_ROOT
from .config import read_augmentation
from .transforms import augment_frame


def main():
    config = read_augmentation()
    output = PROJECT_ROOT/'outputs/analysis/augmentation_preview'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    output.mkdir(parents=True)
    train = pd.read_csv(PROJECT_ROOT/'data/splits/fold_1/train.csv')
    rng = np.random.default_rng(np.random.SeedSequence([config.seed, 1]))
    audit = []; plotted = set()
    with tempfile.TemporaryDirectory() as temp:
        for row in train.itertuples():
            original = pd.read_csv(row.path)
            before = extract_episode_features(Path(row.path), FEATURE_CONFIG, feature_names=FEATURE_NAMES)
            for copy in range(config.copies_per_original):
                augmented = augment_frame(original, FEATURE_CONFIG, config, rng)
                path = Path(temp)/'episode.csv';augmented.to_csv(path,index=False)
                after = extract_episode_features(path, FEATURE_CONFIG, feature_names=FEATURE_NAMES)
                audit.append({'source_path':row.path,'label':row.label,'copy':copy+1,
                              **{f'original__{n}':before[n] for n in FEATURE_NAMES},
                              **{f'augmented__{n}':after[n] for n in FEATURE_NAMES},
                              **{f'delta__{n}':after[n]-before[n] for n in FEATURE_NAMES}})
                if row.label not in plotted:
                    plotted.add(row.label)
                    times=original[FEATURE_CONFIG.timestamp_column]*FEATURE_CONFIG.timestamp_scale_to_seconds
                    fig,axes=plt.subplots(2,1,figsize=(11,7),layout='constrained')
                    for ax,suffix in zip(axes,['wr_y','el_p']):
                        col=FEATURE_CONFIG.column_name(suffix)
                        ax.plot(times,original[col],label='original',lw=1.5)
                        ax.plot(times,augmented[col],label='augmented',ls='--',lw=1)
                        ax.set_ylabel(col+' (rad)');ax.set_xlabel('Time (s)');ax.legend();ax.grid(alpha=.2)
                    fig.suptitle(('Failure' if row.label==0 else 'Success')+' / '+Path(row.path).name+' / Fold 1 Train')
                    fig.savefig(output/f'label_{row.label}_preview.png',dpi=150);plt.close(fig)
    pd.DataFrame(audit).to_csv(output/'feature_changes.csv',index=False)
    (output/'augmentation_config.json').write_text(json.dumps(asdict(config),indent=2))
    print('Preview (Fold 1 Train only; no training, no Test):',output)

if __name__=='__main__':
    main()
