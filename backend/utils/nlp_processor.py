import re
from langdetect import detect

def clean_text(text):
    """
    Clean extracted text before RAG pipeline.
    Multilingual-safe: does NOT strip non-ASCII characters.
    - Remove URLs
    - Remove excessive special characters (keep letters from all scripts)
    - Remove extra whitespace
    - Lowercase (only affects Latin-script languages)
    """

    # Remove URLs
    text = re.sub(r"http\S+", " ", text)

    # Remove characters that are clearly noise but keep all Unicode letters/numbers
    # This preserves Hindi, Telugu, Arabic, French, etc.
    text = re.sub(r"[^\w\s.,;:!?\-]", " ", text, flags=re.UNICODE)

    # Collapse extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # Lowercase — safe for all scripts (has no effect on non-Latin scripts)
    text = text.lower()

    return text


def detect_language(text):
    """
    Detect the language of a given text string.
    Returns a language code like 'en', 'hi', 'te', 'fr', 'ar', etc.
    Falls back to 'en' if detection fails.
    """
    try:
        lang = detect(text)
        return lang
    except Exception:
        return "en"