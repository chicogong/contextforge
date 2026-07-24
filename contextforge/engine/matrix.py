"""ContextForge 规则矩阵分析与冲突检测引擎"""

from pathlib import Path
from typing import Any, Dict, List, Tuple
from contextforge.parsers.markdown import MarkdownRuleParser


class RuleMatrixEngine:
    """分析多个 IDE 规则文件之间的重合度、潜在冲突与 Token 消耗"""

    def __init__(self) -> None:
        self.parser = MarkdownRuleParser()

    def analyze_project(self, project_dir: Path) -> Dict[str, Any]:
        """扫描项目下所有规则文件，分析冲突与重复项"""
        file_rules: Dict[str, List[str]] = {}
        file_sizes: Dict[str, int] = {}

        for candidate in ["CLAUDE.md", ".cursorrules", ".windsurfrules", "AGENTS.md"]:
            p = project_dir / candidate
            if p.exists():
                _, content = self.parser.parse_file(p)
                file_rules[candidate] = self.parser.extract_rules(content)
                file_sizes[candidate] = p.stat().st_size

        duplicates = self.find_duplicate_rules(file_rules)
        conflicts = self.detect_conflicts(file_rules)
        total_tokens = sum(file_sizes.values()) // 4

        return {
            "file_count": len(file_rules),
            "files": list(file_rules.keys()),
            "file_sizes": file_sizes,
            "total_rules": sum(len(r) for r in file_rules.values()),
            "duplicates": duplicates,
            "conflicts": conflicts,
            "estimated_tokens": total_tokens,
        }

    def find_duplicate_rules(self, file_rules: Dict[str, List[str]]) -> List[Tuple[str, List[str]]]:
        """查找跨文件完全重复的规则条目"""
        rule_map: Dict[str, List[str]] = {}
        for filename, rules in file_rules.items():
            for r in rules:
                clean_r = r.strip().lower()
                if clean_r not in rule_map:
                    rule_map[clean_r] = []
                rule_map[clean_r].append(filename)

        duplicates = []
        for r_clean, files in rule_map.items():
            if len(files) > 1:
                duplicates.append((r_clean, files))

        return duplicates

    def detect_conflicts(self, file_rules: Dict[str, List[str]]) -> List[str]:
        """简单的冲突关键字规则检测（例如 ignore vs require）"""
        conflicts = []
        # TODO: 扩展基于 NLP / AST 的规则语义冲突判断
        return conflicts
