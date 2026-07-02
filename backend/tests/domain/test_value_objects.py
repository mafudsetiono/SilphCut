import pytest
from pydantic import ValidationError
from app.domain.value_objects import Duration, ConfidenceScore, Progress, Resolution, Timestamp

def test_duration_must_be_positive():
    with pytest.raises(ValidationError):
        Duration(total_ms=-1)
    
    d = Duration(total_ms=100)
    assert d.total_ms == 100

def test_confidence_score_bounds():
    with pytest.raises(ValidationError):
        ConfidenceScore(score=1.5)
        
    with pytest.raises(ValidationError):
        ConfidenceScore(score=-0.1)
        
    c = ConfidenceScore(score=0.95)
    assert c.score == 0.95

def test_progress_bounds():
    with pytest.raises(ValidationError):
        Progress(percent=150.0)
        
    p = Progress(percent=50.0)
    assert p.percent == 50.0

def test_resolution():
    with pytest.raises(ValidationError):
        Resolution(width=0, height=1080)
        
    r = Resolution(width=1920, height=1080)
    assert r.width == 1920

def test_timestamp_positive():
    with pytest.raises(ValidationError):
        Timestamp(start_ms=-10, end_ms=100)
