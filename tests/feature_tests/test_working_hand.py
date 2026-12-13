import tempfile
import unittest
from pathlib import Path

import pandas as pd

from features.config import FeatureConfig
from features.statistics import statistical_features
from working_hand import FINGERS, select_working_hand


class WorkingHandTests(unittest.TestCase):
    def frame(self):
        return pd.DataFrame({
            **{f"state.l_{finger}": [0, 2] for finger in FINGERS},
            **{f"state.r_{finger}": [0, 6] for finger in FINGERS},
            "state.l_hand_thumb_p": [0, 100],
            "action.l_wr_y": [1, 3],
            "action.r_wr_y": [10, 14],
        })

    def test_uses_mean_of_four_state_standard_deviations(self):
        frame = self.frame()
        frame["state.r_hand_middle"] = [6, 0]
        frame["state.r_hand_index"] = [0, 10]
        selected = select_working_hand(frame)
        self.assertEqual((selected.hand, selected.left_mean_std, selected.right_mean_std),
                         ("right", 1.0, 3.5))

    def test_action_statistics_use_state_selection_after_mapping(self):
        frame = self.frame().rename(columns={"state.r_hand_index": "sim_right_index"})
        config = FeatureConfig(hand="auto", source="action",
                               column_mapping={"state.r_hand_index": "sim_right_index"})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "episode.csv"
            frame.to_csv(path, index=False)
            columns = ("action.working_wr_y",)
            self.assertEqual(statistical_features(path, config, columns), {
                "mean__action.working_wr_y": 12.0, "std__action.working_wr_y": 2.0,
                "min__action.working_wr_y": 10.0, "max__action.working_wr_y": 14.0,
            })

    def test_tie_and_missing_state_are_rejected(self):
        frame = self.frame()
        for finger in FINGERS:
            frame[f"state.r_{finger}"] = frame[f"state.l_{finger}"]
        with self.assertRaisesRegex(ValueError, "같아"):
            select_working_hand(frame)
        with self.assertRaisesRegex(ValueError, "state.r_hand_index"):
            select_working_hand(frame.drop(columns="state.r_hand_index"))

    def test_left_wins_and_nonfinite_state_is_rejected(self):
        frame = self.frame()
        for finger in FINGERS:
            frame[f"state.l_{finger}"] = [0, 10]
        self.assertEqual(select_working_hand(frame).hand, "left")
        frame.loc[0, "state.r_hand_index"] = float("nan")
        with self.assertRaisesRegex(ValueError, "NaN"):
            select_working_hand(frame)
