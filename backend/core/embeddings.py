import os
import requests

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def embed_text(text_list):
    """
    Generates embeddings via OpenAI-compatible API (no local model download).
    Uses text-embedding-3-small — fully multilingual, 1536-dim vectors.
    Works for Hindi, Telugu, Tamil, Arabic, French, German, Spanish, etc.
    """
    if not OPENROUTER_API_KEY:
        raise Exception("Missing OPENROUTER_API_KEY in .env")

    url = "https://openrouter.ai/api/v1/embeddings"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "openai/text-embedding-3-small",
        "input": text_list
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        data = response.json()

        if "error" in data:
            raise Exception(f"Embedding API error: {data['error']}")

        # Extract embeddings in order
        embeddings = [item["embedding"] for item in data["data"]]
        return embeddings

    except Exception as e:
        print("EMBEDDING ERROR:", e)
        raise