# Tavor Trail Gear: Ask the Documents

A FastAPI service that answers English and Hebrew questions using only the
store's help documents, and shows which passages each answer came from.
Answers are in the language of the question. If the documents do not contain
the answer, the service says so and returns `answerable: false`.

## Setup and run

Requires Python 3.10+ and a free Gemini API key (https://aistudio.google.com).

```bash
git clone https://github.com/bcsanup-github/python-rag.git && cd python-rag
python -m venv .venv && source  .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  
uvicorn app.main:app --port 8000
```

The first start downloads the embedding model (about 1.1 GB, once).
Wait for "Application startup complete", then:

```bash
curl -X POST http://localhost:8000/ask -H "Content-Type: application/json" \
  -d '{"question": "How much does standard delivery cost?"}'
```

You can also open http://localhost:8000/docs and try questions there.

Environment variables (see `.env.example`): `GEMINI_API_KEY`, `GEMINI_MODEL`,
`GEMINI_TRANSLATE_MODEL`.

Evaluation : `python scripts/evaluate.py` runs all questions in
`questions.json`, prints a score and writes `eval_results.md`. It takes about
1.5 minutes because it pauses between questions to respect the free-tier limit.

## Design

**Pipeline:** question, then translation into the other language, then
retrieval with both versions, then LLM answer, then sources.

- **Chunking:** each document is split on its `#`, `##` and `###` headings.
  Every chunk is one section, and the document title and heading path are
  prepended to the text that is embedded (for example
  "Shipping Policy > Delivery inside Israel > Standard delivery"). The
  repeated "fictional company" line is dropped, and headings without body text
  do not become chunks. This gives 100 chunks. The documents are short and
  cleanly sectioned, so heading-based chunks keep each fact with its context.
  The `passage` returned in `sources` is the clean body text.

- **Embeddings:** `intfloat/multilingual-e5-base`, run locally on CPU. English
  and Hebrew share one vector space, so an English question can find a Hebrew
  chunk. It is free and needs no key. I use the `query:` and `passage:`
  prefixes that E5 models expect.

- **Vector store:** plain NumPy. With 100 normalized vectors, cosine similarity
  is one matrix multiplication. A vector database would add a dependency for no
  benefit at this size.

- **Bilingual retrieval:** a small Gemini call translates the question into the
  other language. I search with both versions and keep each chunk's best score.
  This is what finds Hebrew-only answers for English questions.

- **LLM:** Google Gemini (free tier), read from environment variables. A
  `lite` model does the translation and a stronger model writes the answer.
  The answer call uses temperature 0 and returns JSON:
  `answer`, `answerable` and `used` (the passages it relied on).

- **Sources:** only the passages the LLM says it used, in order, at most 5.

- **Not-in-the-documents:** the LLM decides. A similarity score cannot do it
  (see the decision log). A low score threshold only catches fully off-topic
  questions.

- **Language:** detected in code (Hebrew characters present or not) and passed
  to the LLM explicitly.
  
- **Reliability:** answers retry when Gemini returns 429, and the endpoint
  returns a clean 502 if generation fails. If the translation call fails, the
  service falls back to single-language search.

## Results

Run with `python scripts/evaluate.py`. Score: **6/6**.

| # | Question | System answer | Source | Correct |

| q1 | How much does standard delivery cost, and from what order value is it free? | Standard delivery costs 25 NIS. It is free for orders above 349 NIS. | en_02_shipping_policy.md | yes |

| q2 | I am a Summit Club member. How many days do I have to return an item? | As a Summit Club member, you have 30 days from the delivery date to return an item. | en_03_returns_and_refunds.md | yes |

| q3 | Be'er Sheva branch opening hours on a Tuesday (asked in Hebrew) | שעות הפתיחה של סניף באר שבע ביום שלישי הן מ-9:30 עד 19:00. | he_01_branches_and_pickup.md | yes |

| q4 | Cost per day of a two-person tent and minimum rental (asked in Hebrew) | השכרת אוהל זוגי עולה 60 ₪ ליום. תקופת ההשכרה המינימלית היא 2 ימים. | he_04_gear_rental.md | yes |

| q5 | How much does it cost to replace a zipper at the repair lab? (answer only in a Hebrew doc) | Replacing a zipper at the repair lab costs 90 ₪. | he_03_repair_lab.md | yes |

| q6 | What is the purchase price of the Ridgeline Aravah 2 tent? | The provided documents do not contain information about the purchase price of the Ridgeline Aravah 2 tent. (answerable=false) | none | yes |

I also tested questions outside `questions.json`:

| Question | Result |

| Can I pay with Bit? | Correct, in English, from the Hebrew payments document |
| מה עולה משלוח אקספרס? | Correct, in Hebrew, from the English shipping document |
| What is the capital of France? | Correctly `answerable: false` |
| איך מבטלים סדנה? | Correct, from the workshops document |
| Can I rent a tent in Tel Aviv? | **Wrong:** says "not in the documents", but the documents say there is no rental in Tel Aviv |


## Limitations

- Negative answers ("there is no rental in Tel Aviv") are sometimes missed. The
  right passage is retrieved, but the model answers "not in the documents".

- The free Gemini tier allows about 5 requests per minute per model, and each
  question makes 2 calls, so heavy use will be slow because of retries.
  
- `answerable` depends on the LLM's judgement, so there is no guarantee.

- Retrieval is cross-language, but same-language chunks still get a small
  advantage (the zipper chunk ranked 3rd, not 1st, even with the base model).

- With more time: a reranking step (stretch item b), a Docker setup, automated
  tests with more questions, and caching translations.

