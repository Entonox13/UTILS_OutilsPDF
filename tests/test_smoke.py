from pathlib import Path


def test_repo_layout_exists() -> None:
    assert Path("src").exists()
    assert Path("src/utils/files.py").exists()
    assert Path("src/services/conversion.py").exists()
    assert Path("src/services/merge.py").exists()


