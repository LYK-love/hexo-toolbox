from hexo_fm.core.domain import (
    add_items,
    delete_by_values,
    delete_items,
    rename_item,
    move_item,
    swap_items,
    normalize_items,
)


def test_list_ops():
    items = ["A", "B", "C", "D"]
    assert add_items(items, ["E"]) == ["A", "B", "C", "D", "E"]
    assert delete_items(items, [2, 4]) == ["A", "C"]
    assert delete_by_values(items, ["B", "D"]) == ["A", "C"]
    assert rename_item(items, 2, "BB") == ["A", "BB", "C", "D"]
    assert move_item(items, 4, 1) == ["D", "A", "B", "C"]
    assert swap_items(items, 1, 3) == ["C", "B", "A", "D"]


def test_normalize_items():
    items = ["  A ", "A", "B", "", "  B  ", "C  D", "C D"]
    assert normalize_items(items) == ["A", "B", "C D"]
