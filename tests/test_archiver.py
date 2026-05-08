import pytest
from pathlib import Path
from src.archiver import archive


@pytest.fixture
def session_dirs(tmp_path):
    group = tmp_path / "group"
    action = tmp_path / "action"
    archive_root = tmp_path / "archive"
    group.mkdir()
    action.mkdir()
    (group / "photo1.jpg").write_bytes(b"img1")
    (group / "photo2.jpg").write_bytes(b"img2")
    (action / "action1.jpg").write_bytes(b"act1")
    (action / "action2.jpg").write_bytes(b"act2")
    (action / "action3.jpg").write_bytes(b"act3")
    return group, action, archive_root


def test_group_files_moved_to_archive(session_dirs):
    group, action, archive_root = session_dirs
    archive(42, group, action, archive_root)
    dest = archive_root / "session-42" / "group"
    assert (dest / "photo1.jpg").exists()
    assert (dest / "photo2.jpg").exists()


def test_action_files_moved_to_archive(session_dirs):
    group, action, archive_root = session_dirs
    archive(42, group, action, archive_root)
    dest = archive_root / "session-42" / "action"
    assert (dest / "action1.jpg").exists()
    assert (dest / "action2.jpg").exists()
    assert (dest / "action3.jpg").exists()


def test_source_group_dir_is_empty_after_archive(session_dirs):
    group, action, archive_root = session_dirs
    archive(42, group, action, archive_root)
    assert list(group.iterdir()) == []


def test_source_action_dir_is_empty_after_archive(session_dirs):
    group, action, archive_root = session_dirs
    archive(42, group, action, archive_root)
    assert list(action.iterdir()) == []


def test_file_contents_are_preserved(session_dirs):
    group, action, archive_root = session_dirs
    archive(42, group, action, archive_root)
    dest = archive_root / "session-42" / "group" / "photo1.jpg"
    assert dest.read_bytes() == b"img1"
