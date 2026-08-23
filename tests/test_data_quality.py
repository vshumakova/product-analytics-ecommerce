from src.data_quality import run_checks

def test_source_data_quality():
    assert all(run_checks().values())
