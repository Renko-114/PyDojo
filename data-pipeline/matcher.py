"""练习文件与答案文件匹配器"""

import re
from pathlib import Path
from utils import normalize_title


def extract_title_from_md(filepath: Path) -> str:
    """从 Markdown 文件第一行提取章节标题"""
    text = filepath.read_text(encoding="utf-8")
    first_line = text.strip().split('\n')[0].strip()
    # 去除 markdown 加粗标记
    first_line = re.sub(r'\*\*', '', first_line)
    # 去除开头的 "1 " "01 " 等
    return normalize_title(first_line)


def match_exercises_to_answers(
    exercise_dir: Path,
    answer_dir: Path
) -> list[tuple[Path, Path, str]]:
    """匹配练习文件和答案文件，返回 [(exercise_path, answer_path, chapter_title), ...]

    按标题文本匹配（非数字编号），因为 02-05 有错位。
    """
    exercises = sorted(exercise_dir.glob("*.md"))
    answers = sorted(answer_dir.glob("*.md"))

    # 过滤掉答案文件
    exercise_files = [f for f in exercises if not f.name.startswith("答案")]
    answer_files = [f for f in answers if f.name.startswith("答案")]

    # 构建答案标题索引
    ans_map: dict[str, Path] = {}
    for af in answer_files:
        title = extract_title_from_md(af)
        ans_map[title] = af

    matched = []
    for ef in exercise_files:
        title = extract_title_from_md(ef)
        ans_file = ans_map.get(title)
        if ans_file is None:
            # 尝试模糊匹配
            ans_file = _fuzzy_match(title, ans_map)
        if ans_file:
            matched.append((ef, ans_file, title))
        else:
            print(f"  ⚠ 未找到 '{title}' 的答案文件")

    # 按章节标题排序
    matched.sort(key=lambda x: _chapter_order(x[2]))
    return matched


def _chapter_order(title: str) -> int:
    """根据章节标题返回排序键"""
    order_map = {
        "基础知识": 1, "列表与元组": 2, "字符串": 3,
        "字典与集合": 4, "流程控制": 5, "函数": 6,
        "类与对象": 7, "异常": 8, "模块": 9, "文件": 10,
    }
    return order_map.get(title, 99)


def _fuzzy_match(title: str, ans_map: dict[str, Path]) -> Path | None:
    """模糊匹配：在答案标题中查找包含目标标题的条目"""
    for ans_title, path in ans_map.items():
        if title in ans_title or ans_title in title:
            return path
    return None
