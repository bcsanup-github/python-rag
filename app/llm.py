import json

from google import genai
from google.genai import types

from app.chunker import Chunk
from app.config import GEMINI_API_KEY, GEMINI_MODEL

SYSTEM_PROMPT = """You are a customer-support assistant for Tavor Trail Gear.
Answer the customer's question using ONLY the numbered passages provided.

Rules:
- Reply in the same language as the question (English or Hebrew).
- Keep the answer short and include the specific numbers, prices and conditions asked for.
- The passages may be in a different language from the question. Translate as needed.
- If the passages do not contain the information needed, set "answerable" to false
  and say briefly that the documents do not contain this information. Do NOT guess,
  and do NOT use outside knowledge. A passage that merely mentions the topic
  (for example a product's weight) does not answer a different question (its price).
- "used" lists the numbers of the passages you actually relied on, best first.
  Use an empty list when answerable is false.

Return ONLY JSON: {"answer": string, "answerable": boolean, "used": [int]}"""

_client = None


def _get_client():
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set. Copy .env.example to .env.")
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def generate_answer(question: str, chunks: list[Chunk]) -> dict:
    passages = "\n\n".join(
        f"[{i}] ({c.document}) {c.heading}\n{c.text}" for i, c in enumerate(chunks, 1)
    )
    prompt = f"Passages:\n{passages}\n\nQuestion: {question}"

    response = _get_client().models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            temperature=0,
        ),
    )
    data = json.loads(response.text)
    return {
        "answer": str(data.get("answer", "")),
        "answerable": bool(data.get("answerable", False)),
        "used": [int(i) for i in data.get("used", []) if str(i).isdigit()],
    }