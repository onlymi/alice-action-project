import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from typing import Any
from dataclasses import replace

import numpy as np
import pandas as pd

from tests import ROOT

from experiment.dataset import DatasetConfig
from features.config import FeatureConfig
from features.episode import load_episode, read_joint_frame
from features.extractor import extract_episode_features
from augmentation.transforms import augment_frame
from augmentation.config import AugmentationConfig


class DatasetProfilesTest(unittest.TestCase):
    def test_dataset_rejects_legacy_path_collision_and_bad_counts(self):
        invalid: tuple[dict[str, Any], ...] = (
            {'name':'data2'}, {'n_splits':True}, {'seed':-1},
            {'test_counts':{'success':27,'fail':21}}, {'raw_dir':'data/splits_data1'},
        )
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(ValueError):
                DatasetConfig(**args)
        self.assertEqual(DatasetConfig().development_counts, {0:17,1:23})

    def test_native_column_mapping_and_augmentation_leave_original_intact(self):
        t=np.arange(21)/10
        cfg=FeatureConfig(position_unit='rad',source='state',hand='right',
                          finger_joint_suffixes=('hand_index',),closed_positions={'hand_index':0},
                          open_positions={'hand_index':1},post_opening_window_seconds=.5)
        mapping={}
        frame=pd.DataFrame({'timestamp':t})
        for source in ('state','action'):
            for suffix in cfg.arm_joint_suffixes+cfg.wrist_joint_suffixes+cfg.finger_joint_suffixes:
                raw=(f'observation.state.r_{suffix}' if source=='state' else f'action.r_{suffix}') if suffix!='hand_index' else f'{"observation.state" if source=="state" else "action"}.right_index'
                mapping[f'{source}.r_{suffix}']=raw
                frame[raw]=np.where(t<1,0,np.where(t<1.2,.5,1)) if suffix=='hand_index' else 2*t+(.25 if source=='action' else 0)
        cfg=replace(cfg,column_mapping=mapping)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'native.csv';frame.to_csv(path,index=False);original=path.read_bytes()
            values=extract_episode_features(path,cfg,feature_names=('post_opening_wrist_speed','tracking_error_mae'))
            np.testing.assert_allclose(list(values.values()),[2,.25])
            augmented=augment_frame(frame,cfg,AugmentationConfig(method='jittering',include_fingers=False),np.random.default_rng(42))
            self.assertFalse(np.array_equal(augmented['observation.state.r_wr_y'],frame['observation.state.r_wr_y']))
            self.assertNotIn('state.r_wr_y',augmented)
            self.assertEqual(path.read_bytes(),original)
            frame['state.r_wr_y']=0;frame.to_csv(path,index=False)
            with self.assertRaisesRegex(ValueError,'충돌'):
                read_joint_frame(path,cfg)

    def test_bad_mapping_or_unknown_statistics_joint_fails(self):
        invalid: tuple[dict[str, Any], ...] = (
            {'column_mapping':{'state.r_sh_p':''}},
            {'column_mapping':{'state.r_sh_p':'x','state.r_sh_r':'x'}},
            {'statistics_joint_suffixes':('missing',)},
        )
        for kwargs in invalid:
            with self.assertRaises(ValueError):FeatureConfig(**kwargs)

    def test_joint_statistics_rejects_malformed_mapping_at_input(self):
        from scripts.joint_std import read_column_mapping

        with tempfile.TemporaryDirectory() as folder:
            mapping = Path(folder) / "mapping.json"
            for invalid in ([], {"state.l_wr_y": 5}, {"": "state.wrist"}):
                with self.subTest(mapping=invalid), self.assertRaisesRegex(ValueError, "관절 매핑"):
                    mapping.write_text(json.dumps(invalid))
                    read_column_mapping(mapping)
            mapping.write_text(json.dumps({"state.l_wr_y": "state.wrist"}))
            self.assertEqual(read_column_mapping(mapping), {"state.l_wr_y": "state.wrist"})

    def test_data2_empty_choices_fail_before_training(self):
        env={**os.environ,'ALICE_EXPERIMENT_CONFIG':str(ROOT/'experiment.data2.example.json')}
        result=subprocess.run([sys.executable,'src/train_baseline.py','cv'],cwd=ROOT,env=env,capture_output=True,text=True)
        self.assertEqual(result.returncode,2,result.stderr)
        self.assertIn('모델을 선택하세요',result.stderr)

    def test_synthetic_data2_split_cv_batch_nested_and_saved_test(self):
        # All model fits in this test use synthetic data in a temporary directory.
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);raw=root/'raw';out=root/'outputs';split=root/'splits'
            config=json.loads((ROOT/'experiment.data2.example.json').read_text())
            config['dataset'].update(raw_dir=str(raw),split_dir=str(split),output_root=str(out),
                                     expected_counts={'success':8,'fail':8},test_counts={'success':2,'fail':2},n_splits=4)
            config['model']={'name':'decision_tree','parameters':{'max_depth':2}}
            config['feature_names']=['statistics']
            config['batch']={'feature_groups':{'arms':{'features':['statistics'],'augmentation_enabled':False}},
                             'models':{'tree':config['model']}}
            config['nested_cv'].update(inner_splits=2,feature_groups=config['batch']['feature_groups'],models=config['batch']['models'])
            for name,label in [('success',1),('fail',0)]:
                (raw/name).mkdir(parents=True)
                for i in range(8):
                    frame=pd.DataFrame({'timestamp':np.arange(10)/9.31,'episode_index':i})
                    for j,column in enumerate(json.loads((ROOT / config['column_mapping_file']).read_text()).values()):
                        frame[column]=np.arange(10)*.01+label+i*.001+j*.00001
                    frame.to_csv(raw/name/f'episode_{i:06}.csv',index=False)
            path=root/'config.json';path.write_text(json.dumps(config))
            env={**os.environ,'ALICE_EXPERIMENT_CONFIG':str(path),'PYTHONPATH':str(ROOT/'src'),'MPLBACKEND':'Agg'}
            def run(args):
                result=subprocess.run([sys.executable,*args],cwd=ROOT,env=env,capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stdout[-3000:]+result.stderr)
                return result
            run(['-m','dataset_split'])
            metadata=json.loads((split/'metadata.json').read_text())
            self.assertEqual(metadata['development']['total'],12)
            self.assertEqual(len(pd.read_csv(split/'test.csv')),4)
            self.assertTrue(pd.read_csv(split/'test.csv').episode_id.str.startswith('data2/').all())
            before={p:p.read_bytes() for p in split.rglob('*.csv')}
            denied=subprocess.run([sys.executable,'-m','dataset_split'],cwd=ROOT,env=env,capture_output=True,text=True)
            self.assertNotEqual(denied.returncode,0)
            self.assertTrue(all(p.read_bytes()==v for p,v in before.items()))
            run(['src/train_baseline.py','cv'])
            cv=next(out.glob('statistics/*/decision_tree/cv_*'))
            self.assertEqual(len(pd.read_csv(cv/'oof_predictions.csv')),12)
            self.assertEqual(len(pd.read_csv(cv/'cv_metrics.csv')),4)
            self.assertEqual(len(pd.read_csv(cv/'fold_1/valid_features.csv')),3)
            cv_eval=json.loads((cv/'evaluation_config.json').read_text())
            self.assertEqual((cv_eval['evaluation_split'], cv_eval['model_source'], cv_eval['evaluated_episodes']),
                             ('development_oof', 'fold_refit', 12))
            run(['src/train_baseline.py','test'])
            test=next(out.glob('statistics/*/decision_tree/test_*'))
            test_eval=json.loads((test/'evaluation_config.json').read_text())
            self.assertEqual((test_eval['evaluation_split'], test_eval['model_source'], test_eval['evaluated_episodes']),
                             ('fixed_test', 'development_refit', 4))
            self.assertTrue(test_eval['retrained'])
            run(['src/train_baseline.py','batch-cv'])
            batch=next((out/'batch_cv').iterdir())
            self.assertEqual(pd.read_csv(batch/'summary.csv').status.tolist(),['success'])
            batch_eval=json.loads((batch/'arms/tree/evaluation_config.json').read_text())
            self.assertEqual(batch_eval['evaluation_split'], 'development_oof')
            run(['src/train_baseline.py','nested-cv'])
            nested=next((out/'nested_cv').iterdir())
            self.assertEqual(len(pd.read_csv(nested/'oof_predictions.csv')),12)
            nested_eval=json.loads((nested/'evaluation_config.json').read_text())
            self.assertEqual((nested_eval['protocol'], nested_eval['evaluation_split'], nested_eval['model_source']),
                             ('nested-cv', 'development_oof', 'outer_fold_refit'))
            run(['src/train_baseline.py','saved-test','--model-file',str(nested/'final/model.joblib')])
            saved=next((nested/'final').glob('saved_test_*'))
            self.assertTrue((saved/'test_metrics.csv').is_file())
            saved_eval=json.loads((saved/'evaluation_config.json').read_text())
            self.assertEqual((saved_eval['evaluation_split'], saved_eval['model_source'], saved_eval['evaluated_episodes']),
                             ('fixed_test', 'saved_model', 4))
            self.assertFalse(saved_eval['retrained'])


if __name__=='__main__':unittest.main()
