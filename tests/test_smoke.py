from src.pipeline import run_comparison


def test_pipeline_runs():
    results = run_comparison()
    assert not results['metrics_table'].empty
    assert 'Traditional IDS' in set(results['metrics_table']['Model'])
    assert 'AI-based IDS' in set(results['metrics_table']['Model'])
