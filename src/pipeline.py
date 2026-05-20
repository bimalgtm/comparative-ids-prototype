from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import pandas as pd

from .config import DEFAULT_DATASET_PATH, DEFAULT_METADATA_PATH, DEFAULT_MODEL_PATH, FEATURE_COLUMNS, LABEL_COLUMN, REPORTS_DIR
from .data_utils import describe_dataset, ensure_sample_dataset, load_dataset, prepare_train_test
from .evaluator import combine_predictions, comparison_table, evaluate_predictions
from .ml_detector import MLDetector
from .reporting import write_csv_report
from .traditional_ids import TraditionalIDS


def run_comparison(dataset_path: Path | None = None) -> Dict[str, Any]:
    dataset_path = Path(dataset_path) if dataset_path else DEFAULT_DATASET_PATH
    if dataset_path == DEFAULT_DATASET_PATH and not dataset_path.exists():
        df = ensure_sample_dataset(dataset_path)
    else:
        df = load_dataset(dataset_path)

    bundle = prepare_train_test(df)
    benign_count, attack_count = describe_dataset(df)

    ml_detector = MLDetector(DEFAULT_MODEL_PATH, DEFAULT_METADATA_PATH)
    ml_detector.ensure_model(bundle.X_train, bundle.y_train)
    ai_pred, ai_prob = ml_detector.predict(bundle.X_test)

    traditional_ids = TraditionalIDS(min_rule_hits_for_attack=2)
    traditional_df = traditional_ids.predict(bundle.X_test)

    traditional_eval = evaluate_predictions(bundle.y_test, traditional_df['traditional_prediction'], 'Traditional IDS')
    ai_eval = evaluate_predictions(bundle.y_test, ai_pred, 'AI-based IDS')
    metrics_table = comparison_table(traditional_eval, ai_eval)

    predictions_df = combine_predictions(bundle.X_test, bundle.y_test, traditional_df, ai_pred, ai_prob)
    feature_importance = pd.DataFrame(
        [{'Feature': k, 'Importance': v} for k, v in ml_detector.feature_importance().items()]
    ).sort_values('Importance', ascending=False)

    report_path = write_csv_report(predictions_df, REPORTS_DIR)

    return {
        'dataset_path': str(dataset_path),
        'row_count': len(df),
        'benign_count': benign_count,
        'attack_count': attack_count,
        'metrics_table': metrics_table,
        'predictions_df': predictions_df,
        'feature_importance': feature_importance,
        'report_path': str(report_path),
        'traditional_eval': traditional_eval,
        'ai_eval': ai_eval,
        'x_test': bundle.X_test,
        'y_test': bundle.y_test,
    }
