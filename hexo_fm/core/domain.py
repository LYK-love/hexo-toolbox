from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class FrontMatter:
    raw: dict
    title: str | None = None
    date: str | None = None
    tags: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)


@dataclass
class MarkdownDoc:
    path: str
    front_matter: FrontMatter
    body: str


@dataclass
class EditSession:
    original_tags: List[str]
    original_categories: List[str]
    tags: List[str]
    categories: List[str]

    def reset(self) -> None:
        self.tags = list(self.original_tags)
        self.categories = list(self.original_categories)


# ---- list operations ----

def add_items(items: List[str], new_items: List[str]) -> List[str]:
    return items + new_items


def delete_items(items: List[str], indices: List[int]) -> List[str]:
    keep = []
    idx_set = set(indices)
    for i, item in enumerate(items, start=1):
        if i not in idx_set:
            keep.append(item)
    return keep


def delete_by_values(items: List[str], values: List[str]) -> List[str]:
    value_set = set(values)
    return [item for item in items if item not in value_set]


def rename_item(items: List[str], index: int, new_value: str) -> List[str]:
    if index < 1 or index > len(items):
        raise IndexError("index out of range")
    updated = list(items)
    updated[index - 1] = new_value
    return updated


def move_item(items: List[str], from_index: int, to_index: int) -> List[str]:
    if from_index < 1 or from_index > len(items):
        raise IndexError("from_index out of range")
    if to_index < 1 or to_index > len(items):
        raise IndexError("to_index out of range")
    updated = list(items)
    item = updated.pop(from_index - 1)
    updated.insert(to_index - 1, item)
    return updated


def swap_items(items: List[str], index_a: int, index_b: int) -> List[str]:
    if index_a < 1 or index_a > len(items) or index_b < 1 or index_b > len(items):
        raise IndexError("index out of range")
    updated = list(items)
    updated[index_a - 1], updated[index_b - 1] = updated[index_b - 1], updated[index_a - 1]
    return updated


def normalize_items(items: List[str]) -> List[str]:
    seen = set()
    result = []
    for item in items:
        norm = " ".join(item.strip().split())
        if not norm:
            continue
        if norm not in seen:
            seen.add(norm)
            result.append(norm)
    return result
