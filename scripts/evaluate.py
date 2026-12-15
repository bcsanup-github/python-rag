import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.pipeline import Pipeline

# Key facts each correct answer must contain (digits work for Hebrew answers too)
REQUIRED = {
    "q1": ["25", "349"],
    "q2": ["30"],
    "q3": ["9:30", "19:00"],
    "q4": ["60"],
    "q5": ["90"],
    "q6": [],
}
PAUSE_SECONDS = 13  # free tier: 5 requests per minute


def main():
    pipe = Pipeline()
    questions = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))
    rows, passed = [], 0

    for n, q in enumerate(questions):
        if n:
            time.sleep(PAUSE_SECONDS)
        r = pipe.ask(q["question"])
        docs = [s["document"] for s in r["sources"]]

        answerable_ok = r["answerable"] == q["answerable"]
        source_ok = (q["source_document"] in docs) if q["answerable"] else not docs
        facts_ok = all(f in r["answer"] for f in REQUIRED.get(q["id"], []))
        ok = answerable_ok and source_ok and facts_ok
        passed += ok

        print(f"{q['id']}: {'PASS' if ok else 'FAIL'}  "
              f"(answerable={answerable_ok}, source={source_ok}, facts={facts_ok})")
        print(f"    answer: {r['answer']}")
        rows.append((q["id"], q["question_in_english"], r["answer"], docs, ok))

    print(f"\nScore: {passed}/{len(questions)}")

    lines = ["| # | Question | System answer | Source | Correct |", "|---|---|---|---|---|"]
    for qid, question, answer, docs, ok in rows:
        answer = answer.replace("|", "/").replace("\n", " ")
        lines.append(f"| {qid} | {question} | {answer} | {', '.join(docs) or '-'} | {'yes' if ok else 'no'} |")
    (ROOT / "eval_results.md").write_text("\n".join(lines), encoding="utf-8")
    print("Wrote eval_results.md (paste the table into the README)")


if __name__ == "__main__":
    main()