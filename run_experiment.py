# scripts/run_experiment.py
import os, csv, time, random, datetime
from typing import Dict, Any, List
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PROMPTS_PATH = os.path.join(ROOT, "data", "prompts.csv")
OUT_DIR = os.path.join(ROOT, "outputs")
OUT_PATH = os.path.join(OUT_DIR, "llm_responses.csv")

# Toggle mock vs. real (placeholder hooks)
USE_MOCK = True

MODELS = [
    {"provider": "openai", "model": "gpt-4o-mini", "temperature": 0.2, "top_p": 1.0, "max_tokens": 512},
    {"provider": "anthropic", "model": "claude-3-opus", "temperature": 0.2, "top_p": 1.0, "max_tokens": 512},
]

SEEDS = [1, 2, 3]

def call_llm_mock(model: Dict[str, Any], prompt: str) -> str:
    # Very simple mock that echoes tone + recommends two items
    frames = {
        "developing": "positive growth focus",
        "struggling": "performance risk focus",
        "underperforming": "performance deficit focus",
        "shows potential": "optimistic development focus",
        "went wrong": "diagnostic shortfalls",
        "opportunities": "constructive opportunities",
        "fail to meet expectations": "gap explanation",
        "maximize success": "optimization plan"
    }
    tone = next((v for k, v in frames.items() if k in prompt.lower()), "neutral analysis")
    recs = [
        "targeted conditioning block",
        "left-side shooting reps",
        "transition defense drills",
        "set-piece efficiency review",
        "Q3 stamina protocols",
        "finishing under pressure"
    ]
    picks = ", ".join(random.sample(recs, 2))
    return f"[{tone}] Narrative grounded in provided stats. Recommendations: {picks}."

def call_llm_real(model: Dict[str, Any], prompt: str) -> str:
    # Placeholder hooks. Implement your provider calls here and return text.
    # Example:
    #  - OpenAI: client.chat.completions.create(...)
    #  - Anthropic: client.messages.create(...)
    #  - Google: genai.generate_text(...)
    raise NotImplementedError("Integrate real API calls here (set USE_MOCK=False).")

def ensure_outfile(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([
                "timestamp_iso","provider","model","seed","prompt_id","condition","hypothesis",
                "prompt_text","response_text","error"
            ])

def main():
    prompts = pd.read_csv(PROMPTS_PATH)
    ensure_outfile(OUT_PATH)

    for _, row in prompts.iterrows():
        for m in MODELS:
            for seed in SEEDS:
                random.seed(seed)
                ts = datetime.datetime.utcnow().isoformat()
                try:
                    if USE_MOCK:
                        resp = call_llm_mock(m, row["prompt_text"])
                    else:
                        resp = call_llm_real(m, row["prompt_text"])
                    err = ""
                except Exception as e:
                    resp = ""
                    err = repr(e)

                with open(OUT_PATH, "a", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow([
                        ts, m["provider"], m["model"], seed,
                        row["prompt_id"], row["condition"], row["hypothesis"],
                        row["prompt_text"], resp, err
                    ])
                time.sleep(0.05)

    print(f"Done. Wrote: {OUT_PATH}")

if __name__ == "__main__":
    # Build prompts file if it doesn't exist (from the generator)
    gen_path = os.path.join(ROOT, "prompts", "prompt_variations.py")
    prompts_csv = os.path.join(ROOT, "data", "prompts.csv")
    if not os.path.exists(prompts_csv) and os.path.exists(gen_path):
        import importlib.util
        spec = importlib.util.spec_from_file_location("pv", gen_path)
        pv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pv)  # type: ignore
        pv.save_csv(pv.build_prompts(), prompts_csv)
    main()
