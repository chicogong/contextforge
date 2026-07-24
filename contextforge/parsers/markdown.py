"""Markdown 规则文件解析器"""

from pathlib import Path
from typing import Any, Dict, Tuple
import frontmatter
from markdown_it import MarkdownIt


class MarkdownRuleParser:
    """解析带有 Frontmatter 和黑体/标题章节的 Markdown 规则文件"""

    def __init__(self) -> None:
        self.md = MarkdownIt()

    def parse_file(self, path: Path) -> Tuple[Dict[str, Any], str]:
        """读取文件，返回 (metadata_dict, markdown_body)"""
        if not path.exists():
            return {}, ""
        post = frontmatter.load(path)
        return dict(post.metadata), post.content

    def extract_rules(self, content: str) -> list[str]:
        """提取 Markdown 中的规则条目 (列表项和无序列表)"""
        tokens = self.md.parse(content)
        rules = []
        in_list_item = False
        current_text = []

        for token in tokens:
            if token.type == "list_item_open":
                in_list_item = True
                current_text = []
            elif token.type == "list_item_close":
                in_list_item = False
                item_str = "".join(current_text).strip()
                if item_str:
                    rules.append(item_str)
            elif in_list_item and token.type == "inline":
                current_text.append(token.content)

        return rules
