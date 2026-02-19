import requests
import os

API_KEY = os.getenv("OPENROUTER_API_KEY")

def generate_answer(question, context, language_code="en"):
    """
    Generate an answer using the LLM.
    - language_code: ISO 639-1 code detected from the user's question (e.g. 'hi', 'te', 'fr')
    - The LLM is explicitly instructed to reply in the same language as the question.
    """
    if not API_KEY:
        raise Exception("Missing OPENROUTER_API_KEY in .env")

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "HTTP-Referer": "http://localhost",
        "X-Title": "RAG App",
        "Content-Type": "application/json"
    }

    system_prompt = (
        f"You are a helpful RAG assistant. "
        f"The user's question is written in language code '{language_code}'. "
        f"You MUST reply ONLY in that same language — do not switch to English or any other language. "
        f"Answer strictly using the provided context. "
        f"If the answer is not found in the context, say so in the same language."
    )

    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
        ]
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        data = response.json()

        if "error" in data:
            print("LLM ERROR:", data)
            return "LLM request failed."

        return data["choices"][0]["message"]["content"]

    except Exception as e:
        print("LLM REQUEST FAILED:", e)
        return "Error generating answer."