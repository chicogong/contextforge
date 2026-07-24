from pathlib import Path
from contextforge.engine.matrix import RuleMatrixEngine


def test_rule_matrix_engine(tmp_path: Path):
    claude = tmp_path / "CLAUDE.md"
    claude.write_text("- Rule A\n- Rule B\n", encoding="utf-8")

    cursor = tmp_path / ".cursorrules"
    cursor.write_text("- Rule A\n- Rule C\n", encoding="utf-8")

    engine = RuleMatrixEngine()
    res = engine.analyze_project(tmp_path)

    assert res["file_count"] == 2
    assert res["total_rules"] == 4
    assert len(res["duplicates"]) == 1
    assert res["duplicates"][0][0] == "rule a"
