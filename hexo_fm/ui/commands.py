from __future__ import annotations

import shlex
from dataclasses import dataclass
from typing import List


@dataclass
class Command:
    name: str
    args: List[str]


def parse_command(raw: str) -> Command:
    parts = shlex.split(raw.strip())
    if not parts:
        return Command(name="", args=[])
    return Command(name=parts[0].lower(), args=parts[1:])


def parse_selection(raw: str, max_index: int) -> List[int]:
    value = raw.strip().lower()
    if value in {"all", "a"}:
        return list(range(1, max_index + 1))
    if value in {"q", "quit", "exit"}:
        return []
    indices: List[int] = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            if not start_s.isdigit() or not end_s.isdigit():
                raise ValueError(f"Invalid range: {part}")
            start = int(start_s)
            end = int(end_s)
            if start > end:
                start, end = end, start
            indices.extend(range(start, end + 1))
        else:
            if not part.isdigit():
                raise ValueError(f"Invalid index: {part}")
            indices.append(int(part))
    indices = [i for i in indices if 1 <= i <= max_index]
    seen = []
    for i in indices:
        if i not in seen:
            seen.append(i)
    return seen


def parse_index_list(raw: str, max_index: int) -> List[int]:
    value = raw.strip().lower()
    if value == "all":
        return list(range(1, max_index + 1))
    return parse_selection(value, max_index)
