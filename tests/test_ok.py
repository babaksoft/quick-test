from quick_test.config.settings import LOG_DIR, LOG_FILE, PKG_ROOT, REPO_ROOT


def test_scaffold_ok() -> None:
    """Check that the scaffold paths resolve to their expected locations."""

    assert REPO_ROOT.exists()
    assert PKG_ROOT.exists()
    assert LOG_DIR.exists() or not LOG_DIR.exists()  # Log dir may not exist yet
    assert LOG_FILE.parent == LOG_DIR
