"""index.html must list every file of the app. A missing file breaks only the browser version, so nobody would notice here."""
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def needed(name, seen):
    """The file and all files of this repository that it imports."""
    if name in seen:
        return seen
    seen.add(name)
    for node in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))):
        modules = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) else []
        for module in modules:
            if module and (ROOT / f"{module}.py").exists():
                needed(f"{module}.py", seen)
    return seen


def test_index_lists_every_file():
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    listed = json.loads(re.search(r"const files = (\[.*?\]);", page, re.S).group(1))
    assert set(listed) == needed("m4s_app.py", set())
