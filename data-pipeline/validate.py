"""校验生成的章节 JSON 数据完整性"""

import json
from pathlib import Path


def validate_chapter(data: dict, filepath: Path) -> list[str]:
    """校验单个章节 JSON，返回错误列表"""
    errors = []

    # 必需字段
    for field in ["id", "title", "order", "sections"]:
        if field not in data:
            errors.append(f"缺少字段: {field}")

    if "sections" not in data:
        return errors

    seen_ids = set()
    total = 0
    total_with_answer = 0

    for sec in data["sections"]:
        for key in ["order", "name", "type", "questions"]:
            if key not in sec:
                errors.append(f"节 '{sec.get('name', '?')}' 缺少字段: {key}")
                continue

        for q in sec.get("questions", []):
            total += 1
            qid = q.get("id", "?")
            if qid in seen_ids:
                errors.append(f"重复 ID: {qid}")
            seen_ids.add(qid)

            # 检查必需字段
            if not q.get("stem"):
                errors.append(f"{qid}: 题干为空")

            # 选择题必须有选项
            if q.get("type") == "single_choice" and not q.get("choices"):
                errors.append(f"{qid}: 选择题缺少选项")

            # 答案检查
            ans = q.get("answer")
            if ans is None or ans == "":
                # 问答题和编程题可以没有标准答案
                if q.get("type") not in ("short_answer", "coding"):
                    errors.append(f"{qid}: 缺少答案")
            else:
                total_with_answer += 1

            # 选择题答案格式
            if q.get("type") == "single_choice" and ans:
                if not isinstance(ans, list):
                    errors.append(f"{qid}: 选择题答案应为列表，实际为 {type(ans).__name__}")

            # 填空题答案格式
            if q.get("type") == "fill_blank" and ans:
                if not isinstance(ans, list):
                    errors.append(f"{qid}: 填空题答案应为列表，实际为 {type(ans).__name__}")

    # 该章至少有一些题有答案
    if total_with_answer == 0 and total > 0:
        errors.append(f"整章 {total} 题均无答案")

    return errors


def validate_all(chapters_dir: Path) -> bool:
    """校验所有章节 JSON，打印报告，返回是否全部通过"""
    json_files = sorted(chapters_dir.glob("ch*.json"))
    all_ok = True
    total_questions = 0
    total_errors = 0

    for jf in json_files:
        data = json.loads(jf.read_text(encoding="utf-8"))
        errors = validate_chapter(data, jf)
        q_count = sum(len(s["questions"]) for s in data.get("sections", []))

        status = "OK" if not errors else f"{len(errors)} ERRORS"
        print(f"  {jf.name:30s}  {data['title']:10s}  {q_count:3d} 题  {status}")
        total_questions += q_count

        for e in errors:
            print(f"    ❌ {e}")
            total_errors += 1
            all_ok = False

    print(f"\n总计: {len(json_files)} 章, {total_questions} 题, {total_errors} 个错误")
    return all_ok


if __name__ == "__main__":
    import sys
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/chapters")
    ok = validate_all(path)
    sys.exit(0 if ok else 1)
