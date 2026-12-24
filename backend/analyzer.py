"""Analysis logic. No web or UI code here."""
import json

MAX_CHARS = 2000
INDICATORS = ["financial_scam", "urgency", "authority_impersonation",
              "emotional_triggers", "suspicious_links", "fake_news"]


class InputError(ValueError):
    """The user's input cannot be analyzed."""


class AnalysisError(RuntimeError):
    """The model failed or returned an unusable answer."""


def validate_text(text):
    """
    Pre:  text can be any value.
    Post: returns trimmed English, Urdu or Roman Urdu script text of
          1 to MAX_CHARS characters, else raises InputError.
    """
    if not isinstance(text, str) or not text.strip():
        raise InputError("Please enter some text.")
    text = text.strip()
    if len(text) > MAX_CHARS:
        raise InputError(f"Text must be {MAX_CHARS} characters or fewer.")
    letters = [c for c in text if c.isalpha()]
    supported = [c for c in letters if c < "\u0250" or "\u0600" <= c <= "\u06FF"
                 or "\u0750" <= c <= "\u077F" or "\uFB50" <= c <= "\uFEFF"]
    if not letters or len(supported) < len(letters) / 2:
        raise InputError("Only English, Urdu and Roman Urdu are supported.")
    return text


def verdict_for(score):
    """
    Pre:  score is a number from 0 to 10.
    Post: returns HIGH (7 or more), MEDIUM (4 or more) or LOW.
    """
    return "HIGH" if score >= 7 else "MEDIUM" if score >= 4 else "LOW"


def parse_result(raw):
    """
    Pre:  raw is the model's reply.
    Post: returns a complete result dict whose verdict matches its score,
          else raises AnalysisError.
    """
    try:
        data = json.loads(raw)
        score = data["risk_score"]
        if type(score) not in (int, float) or not 0 <= score <= 10:
            raise ValueError("bad score")
        flags = data["indicators"]
        return {
            "risk_score": score,
            "verdict": verdict_for(score),
            "detected_language": str(data.get("detected_language", "Unknown")),
            "suspicious_phrases": [p for p in data.get("suspicious_phrases", [])
                                   if isinstance(p, str) and p],
            "indicators": {k: flags.get(k) is True for k in INDICATORS},
            "explanation": str(data.get("explanation", "")),
        }
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise AnalysisError("Could not read the AI's answer. Please try again.") from e


def analyze(text, ask_model):
    """
    Pre:  ask_model is a function that takes text and returns the reply string.
    Post: returns a result dict, or raises InputError or AnalysisError.
    """
    text = validate_text(text)
    try:
        raw = ask_model(text)
    except Exception as e:
        raise AnalysisError("The AI service is unavailable. Please try again.") from e
    return parse_result(raw)
