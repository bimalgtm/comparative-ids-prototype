from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from .config import FEATURE_COLUMNS, LABEL_COLUMN


@dataclass
class DatasetBundle:
    dataframe: pd.DataFrame
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series


def _bounded_normal(rng: np.random.Generator, mean: float, std: float, size: int, low: float, high: float) -> np.ndarray:
    values = rng.normal(mean, std, size)
    return np.clip(values, low, high)


def generate_sample_dataset(n_samples: int = 1200, random_state: int = 42) -> pd.DataFrame:
    """Generate a benchmark-like synthetic dataset for the prototype.

    The synthetic data intentionally contains overlap between benign and attack
    classes so the comparison remains realistic instead of producing trivial
    perfect metrics.
    """
    rng = np.random.default_rng(random_state)
    n_attack = n_samples // 2
    n_benign = n_samples - n_attack

    benign = pd.DataFrame({
        'duration': _bounded_normal(rng, 18, 12, n_benign, 0, 120),
        'src_bytes': _bounded_normal(rng, 2400, 1400, n_benign, 50, 12000),
        'dst_bytes': _bounded_normal(rng, 1700, 1200, n_benign, 0, 8500),
        'count': _bounded_normal(rng, 28, 18, n_benign, 1, 140),
        'srv_count': _bounded_normal(rng, 24, 16, n_benign, 1, 120),
        'serror_rate': _bounded_normal(rng, 0.10, 0.12, n_benign, 0, 0.75),
        'same_srv_rate': _bounded_normal(rng, 0.74, 0.16, n_benign, 0.1, 1.0),
        'dst_host_count': _bounded_normal(rng, 130, 50, n_benign, 5, 255),
        'dst_host_srv_count': _bounded_normal(rng, 145, 45, n_benign, 5, 255),
        'dst_host_same_src_port_rate': _bounded_normal(rng, 0.22, 0.16, n_benign, 0, 1.0),
    })
    benign[LABEL_COLUMN] = 0

    attack = pd.DataFrame({
        'duration': _bounded_normal(rng, 32, 22, n_attack, 0, 180),
        'src_bytes': _bounded_normal(rng, 5000, 2600, n_attack, 80, 20000),
        'dst_bytes': _bounded_normal(rng, 850, 900, n_attack, 0, 6000),
        'count': _bounded_normal(rng, 68, 28, n_attack, 3, 255),
        'srv_count': _bounded_normal(rng, 60, 24, n_attack, 3, 255),
        'serror_rate': _bounded_normal(rng, 0.50, 0.20, n_attack, 0, 1.0),
        'same_srv_rate': _bounded_normal(rng, 0.48, 0.22, n_attack, 0.0, 1.0),
        'dst_host_count': _bounded_normal(rng, 185, 40, n_attack, 5, 255),
        'dst_host_srv_count': _bounded_normal(rng, 100, 50, n_attack, 1, 255),
        'dst_host_same_src_port_rate': _bounded_normal(rng, 0.56, 0.20, n_attack, 0, 1.0),
    })
    attack[LABEL_COLUMN] = 1

    # Inject a small amount of label-noise-like overlap to make the benchmark realistic.
    overlap_size = max(20, n_samples // 20)
    benign_overlap_idx = rng.choice(benign.index.to_numpy(), size=overlap_size, replace=False)
    benign.loc[benign_overlap_idx, ['count', 'srv_count', 'serror_rate']] = attack[['count', 'srv_count', 'serror_rate']].sample(overlap_size, random_state=random_state).to_numpy()

    attack_overlap_idx = rng.choice(attack.index.to_numpy(), size=overlap_size, replace=False)
    attack.loc[attack_overlap_idx, ['same_srv_rate', 'dst_bytes']] = benign[['same_srv_rate', 'dst_bytes']].sample(overlap_size, random_state=random_state + 1).to_numpy()

    df = pd.concat([benign, attack], ignore_index=True)
    df = df.sample(frac=1.0, random_state=random_state).reset_index(drop=True)
    return df


def ensure_sample_dataset(path: Path, n_samples: int = 1200, random_state: int = 42, overwrite: bool = False) -> pd.DataFrame:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not overwrite:
        return pd.read_csv(path)
    df = generate_sample_dataset(n_samples=n_samples, random_state=random_state)
    df.to_csv(path, index=False)
    return df


def load_dataset(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [col for col in FEATURE_COLUMNS + [LABEL_COLUMN] if col not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")
    return df


def prepare_train_test(df: pd.DataFrame, test_size: float = 0.25, random_state: int = 42) -> DatasetBundle:
    X = df[FEATURE_COLUMNS].copy()
    y = df[LABEL_COLUMN].astype(int).copy()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    return DatasetBundle(df, X_train, X_test, y_train, y_test)


def describe_dataset(df: pd.DataFrame) -> Tuple[int, int]:
    benign_count = int((df[LABEL_COLUMN] == 0).sum())
    attack_count = int((df[LABEL_COLUMN] == 1).sum())
    return benign_count, attack_count
