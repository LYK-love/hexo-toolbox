from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

from hexo_fm.core.domain import EditSession, MarkdownDoc
from hexo_fm.parsing.front_matter import parse_yaml, split_front_matter, extract_front_matter
from hexo_fm.io.files import filter_matches


@dataclass
class MatchSummary:
    path: Path
    rel_path: str
    title: str | None
    date: str | None
    tags: list[str]
    categories: list[str]
    text: str


def _build_doc(path: Path, text: str) -> MarkdownDoc:
    yaml_text, body = split_front_matter(text)
    data = parse_yaml(yaml_text)
    fm = extract_front_matter(data)
    return MarkdownDoc(path=str(path), front_matter=fm, body=body)


def search_documents(root: Path, pattern: str, regex: bool, case_sensitive: bool) -> List[MatchSummary]:
    paths_texts = filter_matches(root.rglob("*.md"), pattern, regex, case_sensitive)
    results = []
    for path, text in paths_texts:
        doc = _build_doc(path, text)
        rel = str(path.relative_to(root))
        results.append(MatchSummary(path=path, rel_path=rel, title=doc.front_matter.title, date=doc.front_matter.date, tags=doc.front_matter.tags, categories=doc.front_matter.categories, text=text))
    return results


def build_edit_session(summary: MatchSummary) -> EditSession:
    return EditSession(
        original_tags=list(summary.tags),
        original_categories=list(summary.categories),
        tags=list(summary.tags),
        categories=list(summary.categories),
    )


def load_markdown_doc(path: Path, text: str) -> MarkdownDoc:
    return _build_doc(path, text)
