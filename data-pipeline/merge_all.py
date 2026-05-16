"""编排脚本：匹配章节 → 解析合并 → 输出 JSON → 校验"""

import json
import sys
from pathlib import Path

from matcher import match_exercises_to_answers
from parse_chapter import merge_chapter
from validate import validate_all


def main():
    base = Path(__file__).resolve().parent.parent  # python-practice/
    markdown_dir = base / "data" / "markdown"
    chapters_dir = base / "data" / "chapters"

    chapters_dir.mkdir(parents=True, exist_ok=True)

    # 1. 匹配练习和答案
    print("=== 步骤 1: 匹配练习与答案 ===")
    pairs = match_exercises_to_answers(markdown_dir, markdown_dir)
    if not pairs:
        print("ERROR: 未找到任何匹配的练习-答案对，退出")
        sys.exit(1)

    for ex, ans, title in pairs:
        print(f"  [OK] {ex.name} <-> {ans.name} ({title})")

    # 2. 解析并合并
    print(f"\n=== 步骤 2: 解析 {len(pairs)} 个章节 ===")
    index_entries = []

    for i, (ex_path, ans_path, title) in enumerate(pairs, 1):
        ch_id = f"ch{i:02d}"
        print(f"  解析: {title} → {ch_id}")

        ex_text = ex_path.read_text(encoding="utf-8")
        ans_text = ans_path.read_text(encoding="utf-8")

        try:
            chapter = merge_chapter(ex_text, ans_text, ch_id, title, i)
        except Exception as e:
            print(f"    ERROR 解析失败: {e}")
            import traceback
            traceback.print_exc()
            continue

        # 写入 JSON
        filename = f"{ch_id}-{_safe_filename(title)}.json"
        out_path = chapters_dir / filename
        out_path.write_text(
            json.dumps(chapter, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        q_count = sum(len(s["questions"]) for s in chapter["sections"])
        print(f"    [OK] 输出: {filename} ({q_count} 题)")

        index_entries.append({
            "id": ch_id,
            "title": title,
            "order": i,
            "filename": filename,
            "question_counts": {
                s["type"]: len(s["questions"])
                for s in chapter["sections"]
            },
        })

    # 3. 写入索引
    index_path = chapters_dir / "index.json"
    index_path.write_text(
        json.dumps(index_entries, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"\n  [OK] 索引已写入: index.json")

    # 4. 校验
    print(f"\n=== 步骤 3: 校验 ===")
    ok = validate_all(chapters_dir)

    if ok:
        print("\n[ALL PASS] 全部通过！")
    else:
        print("\n[WARN] 存在错误，请检查上述报告")
        sys.exit(1)


def _safe_filename(title: str) -> str:
    """将中文标题转为安全文件名片段"""
    mapping = {
        "基础知识": "basics",
        "列表与元组": "list-tuple",
        "字符串": "string",
        "字典与集合": "dict-set",
        "流程控制": "flow-control",
        "函数": "function",
        "类与对象": "class-object",
        "异常": "exception",
        "模块": "module",
        "文件": "file",
    }
    return mapping.get(title, title)


if __name__ == "__main__":
    main()
