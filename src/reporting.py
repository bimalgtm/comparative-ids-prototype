from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd


def write_csv_report(df: pd.DataFrame, output_dir: Path, prefix: str = 'comparative_ids_report') -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    path = output_dir / f'{prefix}_{timestamp}.csv'
    df.to_csv(path, index=False)
    return path
