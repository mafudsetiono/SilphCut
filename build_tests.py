import os

files = {
    "backend/tests/domain/test_value_objects.py": """import pytest\nfrom pydantic import ValidationError\nfrom app.domain.value_objects import Duration, ConfidenceScore, Progress, Resolution, Timestamp\n\ndef test_duration_must_be_positive():\n    with pytest.raises(ValidationError):\n        Duration(total_ms=-1)\n    \n    d = Duration(total_ms=100)\n    assert d.total_ms == 100\n\ndef test_confidence_score_bounds():\n    with pytest.raises(ValidationError):\n        ConfidenceScore(score=1.5)\n        \n    with pytest.raises(ValidationError):\n        ConfidenceScore(score=-0.1)\n        \n    c = ConfidenceScore(score=0.95)\n    assert c.score == 0.95\n\ndef test_progress_bounds():\n    with pytest.raises(ValidationError):\n        Progress(percent=150.0)\n        \n    p = Progress(percent=50.0)\n    assert p.percent == 50.0\n\ndef test_resolution():\n    with pytest.raises(ValidationError):\n        Resolution(width=0, height=1080)\n        \n    r = Resolution(width=1920, height=1080)\n    assert r.width == 1920\n\ndef test_timestamp_positive():\n    with pytest.raises(ValidationError):\n        Timestamp(start_ms=-10, end_ms=100)\n"""
}

base = r"d:\SilphCut"
for filepath, content in files.items():
    full_path = os.path.join(base, filepath)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
