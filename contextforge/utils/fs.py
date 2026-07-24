"""文件系统原子写入与格式检测工具"""

import os
import tempfile
from pathlib import Path


def atomic_write(path: Path, content: str, encoding: str = "utf-8") -> None:
    """原子写入：使用临时文件 + os.replace 防止写入中断损坏文件"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding=encoding,
        dir=path.parent,
        delete=False,
        suffix=".tmp",
    ) as tmp:
        tmp.write(content)
        tmp_path = tmp.name
    os.replace(tmp_path, path)


def detect_format(path: Path) -> str:
    """根据文件名与内容嗅探检测规则文件格式"""
    name = path.name.lower()
    if name.endswith(".md"):
        return "markdown"
    if name in {".cursorrules", ".windsurfrules", ".gitignore"}:
        return "plaintext"
    if name.endswith(".json"):
        return "json"
    if name.endswith((".yaml", ".yml", ".toml")):
        return "yaml"
    try:
        head = path.read_text(encoding="utf-8", errors="ignore")[:200]
        if head.startswith("---"):
            return "markdown"
        if head.strip().startswith("{"):
            return "json"
    except OSError:
        pass
    return "plaintext"
