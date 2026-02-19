from fastapi import APIRouter
from pydantic import BaseModel

from core.embeddings import embed_text
from utils.chroma_manager import search_vectors
from core.llm import generate_answer
from utils.nlp_processor import detect_language

router = APIRouter()

class AskRequest(BaseModel):
    question: str

@router.post("/ask")
async def ask_question(req: AskRequest):
    try:
        # Auto-detect the language of the user's question
        detected_lang = detect_language(req.question)
        print(f"Detected language: {detected_lang}")

        # Embed question using multilingual model → 384-d
        question_vec = embed_text([req.question])[0]

        # Search top chunks from ChromaDB
        chunks = search_vectors(question_vec)

        if not chunks:
            return {"answer": "The answer is not present in the document."}

        # Combine into context
        context = "\n".join(chunks)

        # Generate LLM response — pass detected language so reply matches user's language
        answer = generate_answer(req.question, context, language_code=detected_lang)

        return {"answer": answer}

    except Exception as e:
        print("ASK ERROR:", e)
        return {"error": str(e)}