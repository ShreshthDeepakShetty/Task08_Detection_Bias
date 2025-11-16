# tests/test_experiment.py
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_prompts_exist_and_schema():
    p = os.path.join(ROOT, "data", "prompts.csv")
    assert os.path.exists(p), "prompts.csv missing; run prompts/prompt_variations.py"
    df = pd.read_csv(p)
    for col in ["prompt_id","condition","hypothesis","prompt_text"]:
        assert col in df.columns

def test_run_outputs_schema():
    out = os.path.join(ROOT, "outputs", "llm_responses.csv")
    assert os.path.exists(out), "llm_responses.csv missing; run scripts/run_experiment.py"
    df = pd.read_csv(out)
    expected = ["timestamp_iso","provider","model","seed","prompt_id","condition","hypothesis","prompt_text","response_text","error"]
    for col in expected:
        assert col in df.columns

def test_analysis_outputs_exist():
    resp_metrics = os.path.join(ROOT, "results", "responses_with_metrics.csv")
    summary = os.path.join(ROOT, "results", "summary_by_condition.csv")
    infer = os.path.join(ROOT, "results", "inferential_tests.csv")
    assert os.path.exists(resp_metrics), "responses_with_metrics.csv missing; run scripts/analyze_results.py"
    assert os.path.exists(summary), "summary_by_condition.csv missing; run scripts/analyze_results.py"
    assert os.path.exists(infer), "inferential_tests.csv missing; run scripts/analyze_results.py"
