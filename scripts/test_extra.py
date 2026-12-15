import requests

questions = [
    "Can I pay with Bit?",
    "מה עולה משלוח אקספרס?",
    "What is the capital of France?",
    "Can I rent a tent in Tel Aviv?",
    "איך מבטלים סדנה?",
]

for q in questions:
    r = requests.post("http://localhost:8000/ask", json={"question": q})
    data = r.json()
    print(f"\nQ: {q}")
    print(f"  status={r.status_code}")
    print(f"  answer={data.get('answer')}")
    print(f"  answerable={data.get('answerable')}  sources={[s['document'] for s in data.get('sources', [])]}")