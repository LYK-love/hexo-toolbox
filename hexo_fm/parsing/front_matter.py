from __future__ import annotations

from io import StringIO
from typing import Tuple

from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.scalarstring import DoubleQuotedScalarString

from hexo_fm.core.domain import FrontMatter


FM_DELIM = "---"


def split_front_matter(text: str) -> Tuple[str, str]:
    if not text.startswith(FM_DELIM):
        raise ValueError("front-matter must start with ---")
    parts = text.split(FM_DELIM, 2)
    if len(parts) < 3:
        raise ValueError("front-matter missing closing ---")
    _, yaml_text, body = parts
    if yaml_text.startswith("\n"):
        yaml_text = yaml_text[1:]
    if body.startswith("\n"):
        body = body[1:]
    return yaml_text, body


def _yaml() -> YAML:
    y = YAML()
    y.default_flow_style = False
    y.indent(mapping=2, sequence=2, offset=0)
    y.width = 1000
    return y


def parse_yaml(yaml_text: str) -> CommentedMap:
    y = _yaml()
    data = y.load(yaml_text) or CommentedMap()
    if not isinstance(data, CommentedMap):
        raise ValueError("front-matter must be a YAML mapping")
    return data


def _normalize_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value]
    return [str(value)]


def extract_front_matter(data: CommentedMap) -> FrontMatter:
    title = data.get("title")
    date = data.get("date")
    tags = _normalize_list(data.get("tags"))
    categories = _normalize_list(data.get("categories"))
    return FrontMatter(raw=data, title=str(title) if title is not None else None, date=str(date) if date is not None else None, tags=tags, categories=categories)


def _ensure_block_list(seq: list[str]) -> CommentedSeq:
    quoted = [DoubleQuotedScalarString(s) for s in seq]
    out = CommentedSeq(quoted)
    out.fa.set_block_style()
    return out


def update_front_matter(data: CommentedMap, tags: list[str], categories: list[str]) -> CommentedMap:
    data["tags"] = _ensure_block_list(tags)
    data["categories"] = _ensure_block_list(categories)
    return data


def dump_yaml(data: CommentedMap) -> str:
    y = _yaml()
    buf = StringIO()
    y.dump(data, buf)
    return buf.getvalue().rstrip("\n")


def compose_markdown(data: CommentedMap, body: str) -> str:
    yaml_text = dump_yaml(data)
    return f"{FM_DELIM}\n{yaml_text}\n{FM_DELIM}\n{body}"
