
========================================
Fold 1
Train: (32, 10)
Valid: (8, 10)
Traceback (most recent call last):
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/full_factorial/runner.py", line 163, in _run_one
    run_cv(baseline, attempt_dir, augmentation_fn=augment,
    ~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
           before_fit=callback, after_fit=save_fitted_parameters)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/cv/runner.py", line 141, in run_cv
    X_fit, y_fit = augment(train, X_train, y_train, baseline.FEATURE_CONFIG,
                   ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                           baseline.ACTIVE_FEATURE_NAMES, augmentation, fold, fold_output_dir)
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/full_factorial/runner.py", line 118, in augment
    return cached_augment_train(
        manifest, X, y, feature_config, feature_names, config, output_dir,
        cache_root=OUTPUT_ROOT / "cache", code_fingerprint=code_fingerprint,
        allowed_ids=allowed, held_out_ids=held_out,
    )
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/full_factorial/cache.py", line 154, in cached_augment_train
    raise ValueError(f"{source}: 증강 특징이 원본과 같습니다.")
ValueError: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/data/raw/data1_sim/fail/episode_000006.csv: 증강 특징이 원본과 같습니다.
