from __future__ import annotations

import argparse
import re
from pathlib import Path

from hexo_fm.app.orchestrator import build_edit_session, load_markdown_doc, search_documents
from hexo_fm.core.domain import (
    add_items,
    delete_by_values,
    delete_items,
    move_item,
    normalize_items,
    rename_item,
    swap_items,
)
from hexo_fm.io.files import write_output
from hexo_fm.parsing.front_matter import parse_yaml, split_front_matter, update_front_matter, compose_markdown
from hexo_fm.ui.commands import parse_command, parse_index_list, parse_selection


COMMANDS_TEXT = "Commands: add/a, del/d, rename/r, mv/m, swap, normalize, preview/p, undo/u, save/s, next/n, skip, quit/q, ? help"
HELP_TEXT = (
    "Syntax:\n"
    "  add tag|cat <Name> [<Name> ...]\n"
    "  del tag|cat <indices>|all\n"
    "  del tag|cat <Name> [<Name> ...]\n"
    "  rename tag|cat <index> <Name>\n"
    "  mv tag|cat <from> <to>\n"
    "Examples:\n"
    "  add tag \"Tooling\"\n"
    "  add tag Computer Systems\n"
    "  del tag \"Tooling\"\n"
    "  del cat 1-2\n"
    "  rename tag 2 \"New\"\n"
    "  mv tag 3 1\n"
    "Note: If you don't use quotes, the remaining words are treated as ONE name.\n"
    "Tip: To add multiple items, quote each one: add tag \"A\" \"B\""
)
HINT_TEXT = "Type ? for syntax and examples. quit will end editing and go to the save summary."

CLR_RESET = "\033[0m"
CLR_CYAN = "\033[36m"
CLR_GREEN = "\033[32m"
CLR_YELLOW = "\033[33m"
CLR_MAGENTA = "\033[35m"

def _extract_name_values(raw: str, cmd) -> list[str]:
    # If user used quotes, keep each quoted value. Otherwise join remaining tokens as ONE name.
    quoted = re.findall(r"\"([^\"]+)\"|'([^']+)'", raw)
    if quoted:
        values = []
        for a, b in quoted:
            values.append(a or b)
        return values
    if len(cmd.args) <= 1:
        return []
    return [" ".join(cmd.args[1:])]

def _extract_quoted_values(raw: str) -> list[str]:
    quoted = re.findall(r"\"([^\"]+)\"|'([^']+)'", raw)
    values = []
    for a, b in quoted:
        values.append(a or b)
    return values


def _print_mode(regex: bool, case_sensitive: bool) -> None:
    mode = "regex" if regex else "literal"
    case = "case-sensitive" if case_sensitive else "ignore-case"
    print(f"Search mode: {mode}, {case}")


def _summarize_list(items: list[str], max_len: int = 3) -> str:
    if not items:
        return "-"
    if len(items) <= max_len:
        return ", ".join(items)
    return ", ".join(items[:max_len]) + f" (+{len(items)-max_len})"


def _print_matches(matches) -> None:
    for i, m in enumerate(matches, start=1):
        title = m.title or "(no title)"
        tags = _summarize_list(m.tags)
        cats = _summarize_list(m.categories)
        print(f"{i:>3}. {m.rel_path} | {title} | tags: {tags} | cats: {cats}")


def _print_editor_header(summary) -> None:
    print("=" * 60)
    print(f"{CLR_CYAN}📝 File:{CLR_RESET} {summary.rel_path}")
    if summary.title:
        print(f"{CLR_CYAN}Title:{CLR_RESET} {summary.title}")
    if summary.date:
        print(f"{CLR_CYAN}Date:{CLR_RESET} {summary.date}")


def _print_lists(tags: list[str], categories: list[str]) -> None:
    print("Categories:")
    if categories:
        for i, c in enumerate(categories, start=1):
            print(f"  {i}. {c}")
    else:
        print("  (none)")
    print("Tags:")
    if tags:
        for i, t in enumerate(tags, start=1):
            print(f"  {i}. {t}")
    else:
        print("  (none)")


def _target_list(target: str) -> str:
    t = target.lower()
    if t in {"tag", "tags"}:
        return "tags"
    if t in {"cat", "cats", "category", "categories"}:
        return "categories"
    return ""


def _is_dirty(session) -> bool:
    return session.tags != session.original_tags or session.categories != session.original_categories


def _preview(session) -> None:
    print(f"{CLR_YELLOW}👀 Preview (not saved yet){CLR_RESET}")
    print("--- BEFORE ---")
    print("Categories:", session.original_categories)
    print("Tags:", session.original_tags)
    print("--- AFTER ---")
    print("Categories:", session.categories)
    print("Tags:", session.tags)


def _save(summary, session, out_dir: Path, root: Path) -> Path:
    yaml_text, body = split_front_matter(summary.text)
    data = parse_yaml(yaml_text)
    update_front_matter(data, session.tags, session.categories)
    content = compose_markdown(data, body)
    return write_output(out_dir, root, summary.path, content)


def _edit_one(summary, root: Path, out_dir: Path):
    session = build_edit_session(summary)
    show_help = False
    while True:
        _print_editor_header(summary)
        _print_lists(session.tags, session.categories)
        print(f"{CLR_MAGENTA}📘 {COMMANDS_TEXT}{CLR_RESET}")
        print(f"{CLR_MAGENTA}💡 {HINT_TEXT}{CLR_RESET}")
        if show_help:
            print(HELP_TEXT)
        raw = input(f"{CLR_GREEN}👉 Command>{CLR_RESET} ").strip()
        cmd = parse_command(raw)
        if cmd.name in {"?", "help"}:
            show_help = not show_help
            continue
        if cmd.name in {"preview", "p"}:
            _preview(session)
            continue
        if cmd.name in {"undo", "u"}:
            session.reset()
            continue
        if cmd.name in {"save", "s"}:
            saved_path = _save(summary, session, out_dir, root)
            print(f"Saved: {saved_path}")
            return True
        if cmd.name in {"next", "n", "skip"}:
            if _is_dirty(session):
                saved_path = _save(summary, session, out_dir, root)
                print(f"Saved: {saved_path} (auto)")
                return True
            return False
        if cmd.name in {"quit", "q"}:
            if _is_dirty(session):
                saved_path = _save(summary, session, out_dir, root)
                print(f"Saved: {saved_path} (auto)")
            return "quit"
        if cmd.name in {"add", "a"}:
            if len(cmd.args) < 2:
                print("Usage: add tag|cat \"Name\" [\"Name\" ...]")
                continue
            target = _target_list(cmd.args[0])
            if not target:
                print("Target must be tag or cat.")
                continue
            values = _extract_name_values(raw, cmd)
            if target == "tags":
                session.tags = add_items(session.tags, values)
            else:
                session.categories = add_items(session.categories, values)
            continue
        if cmd.name in {"del", "d"}:
            if len(cmd.args) < 2:
                print("Usage: del tag|cat 1,3-5|all | del tag|cat \"Name\" [\"Name\" ...]")
                continue
            target = _target_list(cmd.args[0])
            if not target:
                print("Target must be tag or cat.")
                continue
            items = session.tags if target == "tags" else session.categories
            quoted_values = _extract_quoted_values(raw)
            raw_selector = cmd.args[1]
            if not quoted_values and (raw_selector.lower() == "all" or raw_selector.replace("-", "").replace(",", "").isdigit()):
                try:
                    indices = parse_index_list(raw_selector, len(items))
                except ValueError as exc:
                    print(f"{exc}. Use numbers, ranges like 2-4, or 'all'.")
                    continue
                if not indices:
                    print("No valid indices.")
                    continue
                if target == "tags":
                    session.tags = delete_items(session.tags, indices)
                else:
                    session.categories = delete_items(session.categories, indices)
                continue
            if quoted_values:
                values = quoted_values
            else:
                values = [" ".join(cmd.args[1:])]
            if not values:
                print("Usage: del tag|cat 1,3-5|all | del tag|cat \"Name\" [\"Name\" ...]")
                continue
            if target == "tags":
                session.tags = delete_by_values(session.tags, values)
            else:
                session.categories = delete_by_values(session.categories, values)
            continue
        if cmd.name in {"rename", "r"}:
            if len(cmd.args) < 3:
                print("Usage: rename tag|cat 2 \"New Name\"")
                continue
            target = _target_list(cmd.args[0])
            if not target:
                print("Target must be tag or cat.")
                continue
            index = int(cmd.args[1])
            new_value = cmd.args[2]
            try:
                if target == "tags":
                    session.tags = rename_item(session.tags, index, new_value)
                else:
                    session.categories = rename_item(session.categories, index, new_value)
            except IndexError:
                print("Index out of range.")
            continue
        if cmd.name in {"mv", "m", "move"}:
            if len(cmd.args) < 3:
                print("Usage: mv tag|cat 3 1")
                continue
            target = _target_list(cmd.args[0])
            if not target:
                print("Target must be tag or cat.")
                continue
            from_idx = int(cmd.args[1])
            to_idx = int(cmd.args[2])
            try:
                if target == "tags":
                    session.tags = move_item(session.tags, from_idx, to_idx)
                else:
                    session.categories = move_item(session.categories, from_idx, to_idx)
            except IndexError:
                print("Index out of range.")
            continue
        if cmd.name in {"swap"}:
            if len(cmd.args) < 3:
                print("Usage: swap tag|cat 1 2")
                continue
            target = _target_list(cmd.args[0])
            if not target:
                print("Target must be tag or cat.")
                continue
            a = int(cmd.args[1])
            b = int(cmd.args[2])
            try:
                if target == "tags":
                    session.tags = swap_items(session.tags, a, b)
                else:
                    session.categories = swap_items(session.categories, a, b)
            except IndexError:
                print("Index out of range.")
            continue
        if cmd.name in {"normalize"}:
            if not cmd.args:
                print("Usage: normalize tags|cats|all")
                continue
            target = cmd.args[0].lower()
            if target in {"tags", "tag"}:
                session.tags = normalize_items(session.tags)
            elif target in {"cats", "cat", "categories", "category"}:
                session.categories = normalize_items(session.categories)
            elif target == "all":
                session.tags = normalize_items(session.tags)
                session.categories = normalize_items(session.categories)
            else:
                print("Target must be tags, cats, or all.")
            continue
        if cmd.name == "":
            continue
        print("Unknown command. Type ? for help.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch edit Hexo front-matter categories and tags")
    parser.add_argument("--root", type=str, help="root directory to scan")
    parser.add_argument("--out-dir", type=str, default="outputs", help="output directory")
    parser.add_argument("--case-sensitive", action="store_true", help="case-sensitive search")
    parser.add_argument("--regex", action="store_true", help="regex search")
    args = parser.parse_args()

    root = Path(args.root) if args.root else None
    while root is None:
        user = input(f"{CLR_GREEN}📁 Enter root directory>{CLR_RESET} ").strip()
        if user:
            root = Path(user)
    if not root.exists():
        print(f"Root not found: {root}")
        raise SystemExit(1)

    out_dir = Path(args.out_dir)

    while True:
        _print_mode(args.regex, args.case_sensitive)
        pattern = input(f"{CLR_GREEN}🔎 Enter search pattern (or q to quit)>{CLR_RESET} ").strip()
        if pattern.lower() in {"q", "quit", "exit"}:
            return
        try:
            matches = search_documents(root, pattern, args.regex, args.case_sensitive)
        except re.error as exc:
            print(f"Invalid regex: {exc}. Please try again.")
            continue
        if not matches:
            print("No matches found. Try again.")
            continue
        print(f"Found {len(matches)} matching files:")
        _print_matches(matches)
        sel_raw = input(f"{CLR_GREEN}✅ Select files (e.g. 1,3-5 | all | q)>{CLR_RESET} ").strip()
        if sel_raw.lower() in {"q", "quit", "exit"}:
            return
        indices = parse_selection(sel_raw, len(matches))
        if not indices:
            print("No valid selection.")
            continue
        saved = 0
        for idx in indices:
            summary = matches[idx - 1]
            result = _edit_one(summary, root, out_dir)
            if result == "quit":
                break
            if result:
                saved += 1
        print(f"Session done. Saved {saved} file(s) to {out_dir}")
        input(f"Output directory: {out_dir} (press Enter to exit) ")
        return


if __name__ == "__main__":
    main()
