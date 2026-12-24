import json

import pytest

from analyzer import AnalysisError, InputError, analyze, validate_text


def fake(score=8):
    reply = {"risk_score": score, "indicators": {"urgency": True}}
    return lambda text: json.dumps(reply)


@pytest.mark.parametrize("bad", ["", "   ", None, "a" * 2001, "12345", "你好世界"])
def test_bad_input_is_rejected(bad):
    with pytest.raises(InputError):
        validate_text(bad)


@pytest.mark.parametrize("good", ["Hello", "آپ نے انعام جیتا ہے", "a" * 2000])
def test_good_input_is_accepted(good):
    assert validate_text(good) == good


@pytest.mark.parametrize("score,verdict", [(0, "LOW"), (4, "MEDIUM"), (7, "HIGH")])
def test_verdict_matches_score(score, verdict):
    assert analyze("hi", fake(score))["verdict"] == verdict


def test_missing_indicators_default_to_false():
    result = analyze("hi", fake())
    assert result["indicators"]["urgency"] is True
    assert result["indicators"]["fake_news"] is False


@pytest.mark.parametrize("reply", ["not json", "{}", "[]",
                                   '{"risk_score": 50, "indicators": {}}'])
def test_bad_model_reply_raises_error(reply):
    with pytest.raises(AnalysisError):
        analyze("hi", lambda text: reply)


def test_model_failure_raises_error():
    def broken(text):
        raise TimeoutError
    with pytest.raises(AnalysisError):
        analyze("hi", broken)
