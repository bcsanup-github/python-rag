import json
import re
import time

from google import genai
from google.genai import errors, types

from app.chunker import Chunk
from app.config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TRANSLATE_MODEL


def detect_language(text: str) -> str:
    return "Hebrew" if re.search(r"[\u0590-\u05FF]", text) else "English"


SYSTEM_PROMPT = """You are a customer-support assistant for Tavor Trail Gear.
Answer the customer's question using ONLY the numbered passages provided.

Rules:
- Reply in the language you are told to use in the user message.
- Keep the answer short and include the specific numbers, prices and conditions asked for.
- Write short, simple, grammatical sentences. Do not add information that was not asked for.
- The passages may be in a different language from the question. Translate as needed.
- If the passages do not contain the information needed, set "answerable" to false
  and say briefly that the documents do not contain this information. Do NOT guess,
  and do NOT use outside knowledge. A passage that merely mentions the topic
  (for example a product's weight) does not answer a different question (its price).
- A passage that says something is NOT available (for example "there is no
  rental at the Tel Aviv branch") IS an answer. Set "answerable" to true and say so.
- "used" lists the numbers of the passages you actually relied on, best first.
  Use an empty list when answerable is false.

Return ONLY JSON: {"answer": string, "answerable": boolean, "used": [int]}"""

_client = None
MAX_ATTEMPTS = 4


def _get_client():
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set. Copy .env.example to .env.")
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def _generate(model: str, contents: str, config: types.GenerateContentConfig):
    """Call Gemini; on a 429 (free-tier rate limit) wait and retry."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return _get_client().models.generate_content(
                model=model, contents=contents, config=config
            )
        except errors.ClientError as e:
            if e.code != 429 or attempt == MAX_ATTEMPTS:
                raise
            match = re.search(r"retry in (\d+(?:\.\d+)?)s", str(e))
            wait = float(match.group(1)) + 1 if match else 15 * attempt
            print(f"[llm] rate limited, waiting {wait:.0f}s (attempt {attempt})")
            time.sleep(wait)


def translate_question(question: str) -> str:
    """Translate the question into the other language (English <-> Hebrew)."""
    target = "English" if detect_language(question) == "Hebrew" else "Hebrew"
    response = _generate(
        GEMINI_TRANSLATE_MODEL,
        (
            f"Translate this customer question into {target}. "
            f"Return only the translation, nothing else.\n\n{question}"
        ),
        types.GenerateContentConfig(temperature=0),
    )
    return response.text.strip()


def generate_answer(question: str, chunks: list[Chunk]) -> dict:
    passages = "\n\n".join(
        f"[{i}] ({c.document}) {c.heading}\n{c.text}" for i, c in enumerate(chunks, 1)
    )
    lang = detect_language(question)
    prompt = (
        f"Passages:\n{passages}\n\nQuestion: {question}\n\n"
        f"Write the answer in {lang}."
    )

    response = _generate(
        GEMINI_MODEL,
        prompt,
        types.GenerateContentConfig(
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