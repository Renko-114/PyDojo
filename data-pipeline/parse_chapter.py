"""核心解析器：将练习+答案 Markdown 合并为结构化 JSON"""

import json
import re
from pathlib import Path
from utils import (
    extract_answer_from_choice_line, extract_tf_answer,
    extract_fill_blank_answers, extract_section_info,
    strip_bold, clean_text, normalize_tf_answer,
    CN_NUM,
)

# ── 节标题检测 ──────────────────────────────────────────────

def split_md_by_sections(md_text: str) -> list[tuple[int, str, str]]:
    """将 Markdown 按节标题分割，返回 [(order, sec_name, sec_content), ...]"""
    lines = md_text.split('\n')
    sections = []
    current_order = 0
    current_name = "_preamble"
    current_lines = []

    for line in lines:
        info = extract_section_info(line)
        if info:
            if current_lines:
                sections.append((current_order, current_name, '\n'.join(current_lines)))
            current_order, current_name = info
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_order, current_name, '\n'.join(current_lines)))

    return sections


# ── 题目拆分 ─────────────────────────────────────────────────

def split_into_questions(section_text: str) -> list[tuple[int, str]]:
    """将节内容按题号拆分，返回 [(题号, 题目文本), ...]

    要求题号前必须为空行或文本开头，避免匹配答案中
    的乘法表等代码片段（如 pandoc 渲染的 "1. * 1 = 1"）。
    """
    # 匹配题号 "1." "1．" "1\." 但不匹配 "1 \*"（pandoc 转义的乘法表）
    pattern = re.compile(r'(?:^|\n\s*\n)((?:\*\*)?\s*(\d+)\s*\\?[.．])', re.MULTILINE)
    matches = list(pattern.finditer(section_text))

    questions = []
    for i, m in enumerate(matches):
        q_num = int(m.group(2))
        start = m.start(1)  # 题号起始位置
        end = matches[i + 1].start(1) if i + 1 < len(matches) else len(section_text)
        q_text = section_text[start:end].strip()
        questions.append((q_num, q_text))

    return questions


# ── 题型检测 ─────────────────────────────────────────────────

def detect_question_type(sec_name: str) -> str:
    """根据节名称检测题型"""
    name = sec_name.strip()
    if '选择' in name:
        return 'single_choice'
    if '判断' in name:
        return 'true_false'
    if '填空' in name:
        return 'fill_blank'
    if '编程' in name:
        return 'coding'
    if '问答' in name or '简答' in name or '面试' in name:
        return 'short_answer'
    return 'short_answer'


def detect_multi_select(q_text: str) -> bool:
    """检测是否为多选题"""
    return bool(re.search(r'选\s*\d+\s*项', q_text))


# ── 选择题选项解析 ───────────────────────────────────────────

def parse_choice_options(q_text: str) -> tuple[str, list[dict], str | None]:
    """从选择题文本中分离题干、选项和答案标记。
    返回: (题干, [{"label": "A", "text": "..."}, ...], 从题目中提取的答案字母或None)
    """
    # 匹配选项 A. 或 A．或 B. 等（支持同行和跨行）
    option_pattern = re.compile(r'(?:^|[\s\n])([A-D])\s*[.．]\s*')
    option_matches = list(option_pattern.finditer(q_text))

    if not option_matches:
        return strip_bold(q_text).strip(), [], None

    # 题干：第一个选项之前的部分（+1 跳过选项前的空白字符）
    stem_start = option_matches[0].start() + 1 if option_matches[0].start() > 0 else 0
    stem = q_text[:max(0, stem_start)]
    # 去除题号行首的题号（如 "1. "）
    stem = re.sub(r'^\**\s*\d+\s*[.．\\]\s*', '', stem).strip()
    # 去除末尾答案标记（如 （ D ））
    stem = re.sub(r'\s*[（(]\s*\**[A-D]+\**\s*[）)]\s*$', '', stem)
    stem = strip_bold(stem).strip()

    # 检查题干中是否有答案标记（有些题答案在题干行中）
    ans_match = re.search(r'[（(]\s*\**([A-D]+)\**\s*[）)]', stem)
    stem_answer = list(ans_match.group(1)) if ans_match else None
    if ans_match:
        stem = stem[:ans_match.start()].strip()

    # 解析选项
    choices = []
    for i, m in enumerate(option_matches):
        label = m.group(1)
        start = m.end()
        end = option_matches[i + 1].start() if i + 1 < len(option_matches) else len(q_text)
        text = q_text[start:end].strip()
        # 去除末尾答案标记
        text = re.sub(r'\s*[（(]\s*\**[A-D]+\**\s*[）)]\s*$', '', text)
        text = strip_bold(text).strip()
        # 如果选项文本中包含下一个选项，截断
        next_opt = re.search(r'\s+[A-D]\s*[.．]', text)
        if next_opt:
            text = text[:next_opt.start()].strip()
        choices.append({"label": label, "text": text})

    return stem, choices, stem_answer


# ── 判断题解析 ───────────────────────────────────────────────

def parse_tf_statement(q_text: str) -> str:
    """从判断题文本提取陈述"""
    text = re.sub(r'^\**\s*\d+\s*[.．\\]\s*', '', q_text).strip()
    text = re.sub(r'\s*[（(]\s*\**\s*[）)]\s*$', '', text)
    return strip_bold(text).strip()


# ── 填空题解析 ───────────────────────────────────────────────

def parse_fill_blank_stem(q_text: str) -> str:
    """从填空题文本提取题干"""
    text = re.sub(r'^\**\s*\d+\s*[.．\\]\s*', '', q_text).strip()
    return strip_bold(text).strip()


# ── 简答题/编程题解析 ────────────────────────────────────────

def parse_free_text_stem(q_text: str) -> str:
    """从简答/编程题文本提取题干"""
    text = re.sub(r'^\**\s*\d+\s*[.．\\]\s*', '', q_text).strip()
    return strip_bold(text).strip()


# ── 答案提取 ─────────────────────────────────────────────────

def extract_choice_answer(q_text: str) -> tuple[list[str] | None, str | None]:
    """从选择题答案行提取答案和分析。返回 (答案列表, 分析文本)"""
    # 先尝试从文本中提取答案
    # 全局搜索 （ D ） 或 （ **D** ） 模式
    ans_match = re.search(r'[（(]\s*\**(?P<ans>[A-D]+)\**\s*[）)]', q_text)
    answer = list(ans_match.group("ans")) if ans_match else None

    # 提取分析
    explanation = None
    analysis_match = re.search(r'\n分析[：:]\s*\n?(.+?)(?=\n\d+\s*[.．]|\n\*\*[一二三四五六七八九十]|\Z)', q_text, re.DOTALL)
    if analysis_match:
        explanation = analysis_match.group(1).strip()

    return answer, explanation


def extract_tf_answer_from_text(q_text: str) -> tuple[str | None, str | None]:
    """从判断题答案文本提取答案和分析"""
    ans = extract_tf_answer(q_text)

    explanation = None
    analysis_match = re.search(r'\n分析[：:]\s*\n?(.+?)(?=\n\d+\s*[.．]|\n\*\*[一二三四五六七八九十]|\Z)', q_text, re.DOTALL)
    if analysis_match:
        explanation = analysis_match.group(1).strip()

    return normalize_tf_answer(ans) if ans else None, explanation


def extract_fill_blank_answers_from_text(q_text: str) -> tuple[list[str] | None, str | None]:
    """从填空题答案文本提取答案和分析"""
    answers = extract_fill_blank_answers(q_text)

    explanation = None
    analysis_match = re.search(r'\n分析[：:]\s*\n?(.+?)(?=\n\d+\s*[.．]|\n\*\*[一二三四五六七八九十]|\Z)', q_text, re.DOTALL)
    if analysis_match:
        explanation = analysis_match.group(1).strip()

    return answers if answers else None, explanation


def extract_free_text_answer(q_text: str) -> tuple[str | None, str | None]:
    """从简答/编程题答案文本提取答案内容"""
    # 匹配 "答案：" 或 "**答案：**" 之后的内容
    ans_match = re.search(r'\**(?:答案|参考答案)\**[：:]\s*\n?(.+?)(?=\n\d+\s*[.．]|\n\*\*[一二三四五六七八九十]|\Z)', q_text, re.DOTALL)
    if ans_match:
        answer = ans_match.group(1).strip()
        # 如果答案开头有 "**答案：**" 的形式，去掉
        answer = re.sub(r'^\**答案\**[：:]\s*', '', answer).strip()
        return answer, None
    return None, None


# ── 问题数据格式化（移除答案标记后的干净文本） ─────────────────

def clean_stem_for_display(stem: str, q_type: str) -> str:
    """清理题干文本，移除答案标记，用于前端显示"""
    # 移除可能残留的答案标记
    stem = re.sub(r'\s*[（(]\s*\**[A-D√×]+\**\s*[）)]\s*$', '', stem)
    stem = re.sub(r'\s*[（(]\s*\**\s*[）)]\s*$', '', stem)  # 空括号
    # 移除方括号答案标记（填空题答案文件残留）
    stem = re.sub(r'\[(.+?)\]\{\.underline\}', '______', stem)
    return stem.strip()


# ── 主解析函数 ───────────────────────────────────────────────

def parse_exercise(md_text: str) -> list[dict]:
    """解析练习题 MD → sections 列表（无答案）"""
    sections_raw = split_md_by_sections(md_text)
    results = []

    for sec_order, sec_name, sec_content in sections_raw:
        if sec_order == 0:  # 跳过前言
            continue

        q_type = detect_question_type(sec_name)
        questions = split_into_questions(sec_content)
        items = []

        for q_num, q_text in questions:
            if q_type == 'single_choice':
                stem, choices, _ = parse_choice_options(q_text)
                stem = clean_stem_for_display(stem, q_type)
                is_multi = detect_multi_select(q_text)
                items.append({
                    "number": q_num,
                    "type": q_type,
                    "stem": stem,
                    "choices": choices,
                    "is_multi_select": is_multi,
                })
            elif q_type == 'true_false':
                stem = parse_tf_statement(q_text)
                stem = clean_stem_for_display(stem, q_type)
                items.append({
                    "number": q_num,
                    "type": q_type,
                    "stem": stem,
                })
            elif q_type == 'fill_blank':
                stem = parse_fill_blank_stem(q_text)
                stem = clean_stem_for_display(stem, q_type)
                items.append({
                    "number": q_num,
                    "type": q_type,
                    "stem": stem,
                })
            else:  # short_answer / coding
                stem = parse_free_text_stem(q_text)
                stem = clean_stem_for_display(stem, q_type)
                items.append({
                    "number": q_num,
                    "type": q_type,
                    "stem": stem,
                })

        if items:
            results.append({
                "order": sec_order,
                "name": sec_name,
                "type": q_type,
                "questions": items,
            })

    return results


def parse_answer(md_text: str) -> dict[tuple[int, int], dict]:
    """解析答案 MD → {(section_order, question_number): {answer, explanation}, ...}"""
    sections_raw = split_md_by_sections(md_text)
    results = {}

    for sec_order, sec_name, sec_content in sections_raw:
        if sec_order == 0:
            continue

        q_type = detect_question_type(sec_name)
        questions = split_into_questions(sec_content)

        for q_num, q_text in questions:
            key = (sec_order, q_num)
            entry = {}

            if q_type == 'single_choice':
                ans, expl = extract_choice_answer(q_text)
                entry["answer"] = ans
                entry["explanation"] = expl
            elif q_type == 'true_false':
                ans, expl = extract_tf_answer_from_text(q_text)
                entry["answer"] = ans
                entry["explanation"] = expl
            elif q_type == 'fill_blank':
                ans, expl = extract_fill_blank_answers_from_text(q_text)
                entry["answer"] = ans
                entry["explanation"] = expl
            else:  # short_answer / coding
                ans, expl = extract_free_text_answer(q_text)
                entry["answer"] = ans
                entry["explanation"] = expl

            if entry.get("answer") is not None or entry.get("explanation") is not None:
                results[key] = entry

    return results


def merge_chapter(
    exercise_md_text: str,
    answer_md_text: str,
    chapter_id: str,
    chapter_title: str,
    chapter_order: int,
) -> dict:
    """合并练习和答案，生成完整的章节 JSON"""
    exercise_sections = parse_exercise(exercise_md_text)
    answer_map = parse_answer(answer_md_text)

    # 如果答案文件有额外的节（如编程题只出现在答案中），追加到 exercise 后
    answer_sections = split_md_by_sections(answer_md_text)
    existing_section_orders = {s["order"] for s in exercise_sections}

    for sec_order, sec_name, sec_content in answer_sections:
        if sec_order == 0 or sec_order in existing_section_orders:
            continue
        q_type = detect_question_type(sec_name)
        questions = split_into_questions(sec_content)
        items = []
        for q_num, q_text in questions:
            key = (sec_order, q_num)
            ans_data = answer_map.get(key, {})
            stem = parse_free_text_stem(q_text)
            stem = clean_stem_for_display(stem, q_type)
            items.append({
                "number": q_num,
                "type": q_type,
                "stem": stem,
                "answer": ans_data.get("answer"),
                "explanation": ans_data.get("explanation"),
            })
        if items:
            exercise_sections.append({
                "order": sec_order,
                "name": sec_name,
                "type": q_type,
                "questions": items,
            })

    # 合并答案到练习题目
    question_counter = 0
    for section in exercise_sections:
        for q in section["questions"]:
            question_counter += 1
            q["id"] = f"{chapter_id}-{q['type'][:2]}-{q['number']:02d}"

            key = (section["order"], q["number"])
            ans_data = answer_map.get(key, {})

            # 仅从此处填充 answer + explanation
            if "answer" not in q:
                q["answer"] = ans_data.get("answer")
                q["explanation"] = ans_data.get("explanation")

            # 标准化判断题答案
            if q["type"] == "true_false" and isinstance(q["answer"], str):
                q["answer"] = normalize_tf_answer(q["answer"])
            # 标准化填空题答案（确保是列表）
            if q["type"] == "fill_blank" and not isinstance(q.get("answer"), list):
                if q.get("answer"):
                    q["answer"] = [q["answer"]]

            # 清理 None 值
            if q.get("answer") is None:
                q["answer"] = ""
            if q.get("explanation") is None:
                del q["explanation"]

    # 按 section.order 排序
    exercise_sections.sort(key=lambda s: s["order"])

    return {
        "id": chapter_id,
        "title": chapter_title,
        "order": chapter_order,
        "total_questions": question_counter,
        "sections": exercise_sections,
    }
