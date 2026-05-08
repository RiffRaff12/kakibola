import json
import pytest
from pathlib import Path
from src.session_counter import get_current, increment


@pytest.fixture
def counter_file(tmp_path):
    f = tmp_path / "session.json"
    f.write_text(json.dumps({"current": 42}))
    return f


def test_get_current_reads_from_file(counter_file):
    assert get_current(counter_file) == 42


def test_increment_writes_next_value(counter_file):
    increment(counter_file)
    assert get_current(counter_file) == 43


def test_increment_is_idempotent_across_multiple_calls(counter_file):
    increment(counter_file)
    increment(counter_file)
    assert get_current(counter_file) == 44


def test_missing_file_initialises_to_42(tmp_path):
    missing = tmp_path / "session.json"
    assert get_current(missing) == 42


def test_increment_on_missing_file_creates_and_writes(tmp_path):
    missing = tmp_path / "session.json"
    increment(missing)
    assert get_current(missing) == 43
