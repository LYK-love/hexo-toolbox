from hexo_fm.parsing.front_matter import (
    split_front_matter,
    parse_yaml,
    extract_front_matter,
    update_front_matter,
    compose_markdown,
)


def test_split_and_compose_roundtrip():
    text = """---\ntitle: Hello\ntags: A\n---\nBody line\n"""
    yaml_text, body = split_front_matter(text)
    data = parse_yaml(yaml_text)
    fm = extract_front_matter(data)
    assert fm.title == "Hello"
    assert fm.tags == ["A"]
    update_front_matter(data, ["One", "Two"], ["Cat"])
    out = compose_markdown(data, body)
    assert out.startswith("---\n")
    assert "tags:\n  - \"One\"\n  - \"Two\"" in out
    assert "categories:\n  - \"Cat\"" in out
    assert out.endswith("Body line\n")


def test_extract_list_string_absent():
    text = """---\nfoo: bar\ntags: [X, Y]\n---\nBody\n"""
    yaml_text, _ = split_front_matter(text)
    data = parse_yaml(yaml_text)
    fm = extract_front_matter(data)
    assert fm.tags == ["X", "Y"]
    assert fm.categories == []
