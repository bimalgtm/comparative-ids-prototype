from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score


@dataclass
class EvaluationResult:
    name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    false_positive_rate: float
    true_negatives: int
    false_positives: int
    false_negatives: int
    true_positives: int

    def as_dict(self) -> Dict[str, float | int | str]:
        return {
            'Model': self.name,
            'Accuracy': self.accuracy,
            'Precision': self.precision,
            'Recall': self.recall,
            'F1-Score': self.f1_score,
            'False Positive Rate': self.false_positive_rate,
            'TN': self.true_negatives,
            'FP': self.false_positives,
            'FN': self.false_negatives,
            'TP': self.true_positives,
        }


def evaluate_predictions(y_true: pd.Series, y_pred: pd.Series, name: str) -> EvaluationResult:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    false_positive_rate = fp / (fp + tn) if (fp + tn) else 0.0
    return EvaluationResult(
        name=name,
        accuracy=float(accuracy_score(y_true, y_pred)),
        precision=float(precision_score(y_true, y_pred, zero_division=0)),
        recall=float(recall_score(y_true, y_pred, zero_division=0)),
        f1_score=float(f1_score(y_true, y_pred, zero_division=0)),
        false_positive_rate=float(false_positive_rate),
        true_negatives=int(tn),
        false_positives=int(fp),
        false_negatives=int(fn),
        true_positives=int(tp),
    )


def comparison_table(*results: EvaluationResult) -> pd.DataFrame:
    df = pd.DataFrame([r.as_dict() for r in results])
    metric_cols = ['Accuracy', 'Precision', 'Recall', 'F1-Score', 'False Positive Rate']
    for col in metric_cols:
        df[col] = df[col].map(lambda x: round(float(x), 4))
    return df


def combine_predictions(X_test: pd.DataFrame, y_test: pd.Series, traditional_df: pd.DataFrame, ai_pred: pd.Series, ai_prob: pd.Series) -> pd.DataFrame:
    combined = X_test.copy()
    combined['actual_label'] = y_test
    combined = combined.join(traditional_df)
    combined['ai_prediction'] = ai_pred
    combined['ai_attack_probability'] = ai_prob.round(4)
    return combined.reset_index(drop=True)
