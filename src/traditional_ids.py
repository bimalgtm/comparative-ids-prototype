from __future__ import annotations

from dataclasses import dataclass
from typing import List

import pandas as pd

from .config import FEATURE_COLUMNS


@dataclass
class RuleDecision:
    prediction: int
    matched_rules: List[str]
    score: int


class TraditionalIDS:
    """Simple transparent rule-based IDS.

    The rules are intentionally interpretable so that the user can explain the
    logic during supervisor demonstrations and dissertation evaluation.
    """

    def __init__(self, min_rule_hits_for_attack: int = 2) -> None:
        self.min_rule_hits_for_attack = min_rule_hits_for_attack

    def evaluate_row(self, row: pd.Series) -> RuleDecision:
        rules: List[str] = []
        if row['serror_rate'] > 0.45:
            rules.append('High server error rate')
        if row['count'] > 65:
            rules.append('Unusually high connection count')
        if row['srv_count'] > 60:
            rules.append('High service request count')
        if row['src_bytes'] > 5000 and row['dst_bytes'] < 800:
            rules.append('Large outbound bytes with limited response bytes')
        if row['same_srv_rate'] < 0.55:
            rules.append('Low same-service traffic consistency')
        if row['dst_host_same_src_port_rate'] > 0.5:
            rules.append('Repeated source-port reuse to destination host')
        if row['dst_host_count'] > 180 and row['dst_host_srv_count'] < 130:
            rules.append('Wide host scan-like distribution')

        score = len(rules)
        prediction = int(score >= self.min_rule_hits_for_attack)
        return RuleDecision(prediction=prediction, matched_rules=rules, score=score)

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        missing = [col for col in FEATURE_COLUMNS if col not in X.columns]
        if missing:
            raise ValueError(f'Missing required feature columns for traditional IDS: {missing}')

        decisions = [self.evaluate_row(row) for _, row in X.iterrows()]
        results = pd.DataFrame({
            'traditional_prediction': [d.prediction for d in decisions],
            'traditional_rule_score': [d.score for d in decisions],
            'traditional_rule_matches': ['; '.join(d.matched_rules) if d.matched_rules else 'No rule triggered' for d in decisions],
        })
        return results
