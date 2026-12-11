"""모든 후보의 선택용 CV 지표를 행렬로 저장합니다."""
import numpy as np
import pandas as pd

METRICS = ('accuracy', 'balanced_accuracy', 'macro_f1', 'failure_recall')


def save_candidate_matrices(rows, groups, models, folder, title):
    folder.mkdir(parents=True, exist_ok=True)
    lines = [f'# {title}', '', '각 셀은 Fold 평균 ± 표본 표준편차이며, 다음 줄은 최소~최대입니다. 후보 선택용 CV 지표입니다.', '']
    for metric in METRICS:
        matrix = pd.DataFrame('미완료', index=list(groups), columns=list(models))
        matrix.index.name = 'feature_group'
        for row in rows:
            if row['status'] == 'success':
                samples = row['fold_scores']
                values = np.asarray([score[metric] for score in samples], dtype=float)
                matrix.loc[row['group'], row['model_variant']] = (
                    f'{values.mean():.4f} ± {values.std(ddof=1):.4f}<br>'
                    f'범위 {values.min():.4f}~{values.max():.4f}'
                )
            else:
                matrix.loc[row['group'], row['model_variant']] = '실패'
        matrix.to_csv(folder / f'matrix_{metric}.csv')
        lines += [f'## {metric}', '', '| 특징 그룹 | ' + ' | '.join(models) + ' |',
                  '|---|' + '---|' * len(models)]
        for group in groups:
            lines.append('| ' + group + ' | ' + ' | '.join(matrix.loc[group].tolist()) + ' |')
        lines.append('')
    failed = [row for row in rows if row['status'] != 'success']
    if failed:
        lines += ['## 후보 오류', '']
        lines.extend(f'- {row["group"]} / {row["model_variant"]}: {row["error"]}' for row in failed)
    (folder / 'candidate_comparison.md').write_text('\n'.join(lines), encoding='utf-8')
    return lines
