from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, List, Tuple


def find_md_files(root: Path) -> List[Path]:
    return sorted(p for p in root.rglob("*.md") if p.is_file())


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def search_text(text: str, pattern: str, regex: bool, case_sensitive: bool) -> bool:
    flags = 0 if case_sensitive else re.IGNORECASE
    if regex:
        return re.search(pattern, text, flags=flags) is not None
    if not case_sensitive:
        return pattern.lower() in text.lower()
    return pattern in text


def filter_matches(paths: Iterable[Path], pattern: str, regex: bool, case_sensitive: bool) -> List[Tuple[Path, str]]:
    matches = []
    for path in paths:
        text = read_text(path)
        if search_text(text, pattern, regex, case_sensitive):
            matches.append((path, text))
    return matches


def write_output(out_dir: Path, root: Path, source_path: Path, content: str) -> Path:
    rel = source_path.relative_to(root)
    target = out_dir / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target
