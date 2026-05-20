from __future__ import annotations

from pathlib import Path

from src.pipeline import run_comparison


def main() -> None:
    results = run_comparison(Path('data/sample_network_traffic.csv'))
    print('\nComparative IDS metrics\n')
    print(results['metrics_table'].to_string(index=False))
    print(f"\nDetailed report saved to: {results['report_path']}")


if __name__ == '__main__':
    main()
