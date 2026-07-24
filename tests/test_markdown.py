from pathlib import Path
from contextforge.parsers.markdown import MarkdownRuleParser


def test_markdown_parser(tmp_path: Path):
    rule_file = tmp_path / "CLAUDE.md"
    rule_file.write_text(
        "---\ntitle: Test\n---\n\n## Rules\n- Do not output secret keys\n- Use type hints\n",
        encoding="utf-8",
    )

    parser = MarkdownRuleParser()
    metadata, content = parser.parse_file(rule_file)
    assert metadata["title"] == "Test"

    rules = parser.extract_rules(content)
    assert len(rules) == 2
    assert "Do not output secret keys" in rules
    assert "Use type hints" in rules
