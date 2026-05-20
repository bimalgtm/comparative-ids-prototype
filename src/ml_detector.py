from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Tuple

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import DEFAULT_METADATA_PATH, DEFAULT_MODEL_PATH, FEATURE_COLUMNS


class MLDetector:
    def __init__(self, model_path: Path = DEFAULT_MODEL_PATH, metadata_path: Path = DEFAULT_METADATA_PATH) -> None:
        self.model_path = Path(model_path)
        self.metadata_path = Path(metadata_path)
        self.pipeline: Pipeline | None = None

    def train(self, X_train: pd.DataFrame, y_train: pd.Series) -> Pipeline:
        pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', RandomForestClassifier(
                n_estimators=200,
                max_depth=8,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced_subsample',
            )),
        ])
        pipeline.fit(X_train[FEATURE_COLUMNS], y_train)
        self.pipeline = pipeline
        return pipeline

    def save(self) -> None:
        if self.pipeline is None:
            raise RuntimeError('No trained pipeline available to save.')
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.pipeline, self.model_path)
        metadata = {
            'feature_columns': FEATURE_COLUMNS,
            'model_type': 'RandomForestClassifier',
            'purpose': 'Comparative IDS prototype',
        }
        self.metadata_path.write_text(json.dumps(metadata, indent=2), encoding='utf-8')

    def load(self) -> Pipeline:
        if not self.model_path.exists():
            raise FileNotFoundError(f'Model not found at {self.model_path}')
        self.pipeline = joblib.load(self.model_path)
        return self.pipeline

    def ensure_model(self, X_train: pd.DataFrame, y_train: pd.Series) -> Pipeline:
        if self.model_path.exists():
            return self.load()
        self.train(X_train, y_train)
        self.save()
        return self.pipeline  # type: ignore[return-value]

    def predict(self, X: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
        if self.pipeline is None:
            self.load()
        assert self.pipeline is not None
        predictions = pd.Series(self.pipeline.predict(X[FEATURE_COLUMNS]), index=X.index, name='ai_prediction')
        if hasattr(self.pipeline, 'predict_proba'):
            probabilities = pd.Series(self.pipeline.predict_proba(X[FEATURE_COLUMNS])[:, 1], index=X.index, name='ai_attack_probability')
        else:
            probabilities = pd.Series([0.0] * len(X), index=X.index, name='ai_attack_probability')
        return predictions, probabilities

    def feature_importance(self) -> Dict[str, float]:
        if self.pipeline is None:
            self.load()
        assert self.pipeline is not None
        classifier = self.pipeline.named_steps['classifier']
        importances = getattr(classifier, 'feature_importances_', None)
        if importances is None:
            return {}
        return {feature: float(value) for feature, value in zip(FEATURE_COLUMNS, importances)}
