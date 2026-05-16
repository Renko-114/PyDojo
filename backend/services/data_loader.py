"""启动时加载全部章节数据到内存"""

import json
from pathlib import Path
from config import DATA_DIR

_chapters: dict[str, dict] = {}
_index: list[dict] = []


def load_all() -> None:
    global _chapters, _index

    index_path = DATA_DIR / "index.json"
    if not index_path.exists():
        raise FileNotFoundError(f"索引文件不存在: {index_path}")

    _index = json.loads(index_path.read_text(encoding="utf-8"))

    for entry in _index:
        ch_path = DATA_DIR / entry["filename"]
        if ch_path.exists():
            _chapters[entry["id"]] = json.loads(ch_path.read_text(encoding="utf-8"))
        else:
            print(f"  WARN: 章节文件不存在: {ch_path}")


def get_index() -> list[dict]:
    return _index


def get_chapter(chapter_id: str) -> dict | None:
    return _chapters.get(chapter_id)


def get_all_chapters() -> dict[str, dict]:
    return _chapters
