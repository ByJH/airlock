from airlock import recon


def test_reads_skill_frontmatter():
    bom = recon.build_bom("examples/benign-skill")
    assert bom.kind == "skill"
    assert bom.name == "date-formatter"
    assert "format_date.py" in bom.entrypoints


def test_missing_path_raises():
    import pytest

    with pytest.raises(FileNotFoundError):
        recon.build_bom("examples/does-not-exist")
