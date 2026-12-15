from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException 
from pydantic import BaseModel, Field

from app.pipeline import Pipeline
state: dict = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    state["pipeline"] = Pipeline()
    yield
    state.clear()

app = FastAPI(title="Tavor Trail Gear: ASK THE DOCUMENTS", lifespan=lifespan)

class AskRequest(BaseModel):
    question: str = Field(min_length=1)

class Source(BaseModel):
    document: str
    passage: str

class AskResponse(BaseModel):
    answer: str
    answerable: bool
    sources: list[Source]

@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="question must be empty")
    try:
        return state["pipeline"].ask(question)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"answer generation failed: {e}")
