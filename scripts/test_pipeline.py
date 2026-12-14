import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.pipeline import Pipeline

pipe = Pipeline()
questions = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))

for q in questions:
    r = pipe.ask(q["question"])
    print(f"\n{q['id']}: {q['question_in_english']}")
    print(f"  expected : {q['expected_answer']}")
    print(f"  answer   : {r['answer']}")
    print(f"  answerable={r['answerable']}  sources={[s['document'] for s in r['sources']]}")