"""文本标准化与答案提取工具"""

import re


# 中文数字 → 阿拉伯数字
CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
          "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def normalize_title(text: str) -> str:
    """从标题中提取纯主题名，去除编号和空白"""
    text = text.strip().lstrip("#").strip()
    # 去除开头的 "1 " "01 " "1、" 等编号
    text = re.sub(r'^[\d\s]+\s*', '', text)
    text = re.sub(r'^[一二三四五六七八九十]+[、.]?\s*', '', text)
    # 去除 "答案-" 或 "答案-" 前缀（答案文件专有）
    text = re.sub(r'^答案[-]?\s*', '', text)
    # 去除多余空白
    text = re.sub(r'\s+', '', text)
    return text


def normalize_section_name(name: str) -> str:
    """标准化节名称，修复重复编号"""
    name = name.strip()
    # 标准化中文数字
    for cn, num in CN_NUM.items():
        name = name.replace(f"{cn}、", f"{num}、")
    return name


def extract_answer_from_choice_line(line: str) -> list[str] | None:
    """从选择题答案行提取答案字母，支持（D）（**C**）（AB）等格式"""
    # 匹配 （ D ） 或 （ **C** ） 或 (AB) 等
    m = re.search(r'[（(]\s*\**(?P<ans>[A-D]+)\**\s*[）)]', line)
    if m:
        return list(m.group("ans"))
    return None


def extract_tf_answer(line: str) -> str | None:
    """从判断题答案行提取 √ 或 ×"""
    m = re.search(r'[（(]\s*\**([√×])\**\s*[）)]', line)
    if m:
        return m.group(1)
    return None


def extract_fill_blank_answers(text: str) -> list[str]:
    """从填空题答案中提取 [value]{.underline} 格式的答案"""
    matches = re.findall(r'\[(.+?)\]\{\.underline\}', text)
    return matches


def extract_section_info(line: str) -> tuple[int, str] | None:
    """从节标题提取序号和名称。如 '一、选择题' → (1, '一、选择题')"""
    m = re.match(r'^\**\s*([一二三四五六七八九十]+)[、.]\s*(.+?)\**\s*$', line)
    if m:
        cn_num = m.group(1)
        sec_name = f"{cn_num}、{m.group(2)}"
        order = CN_NUM.get(cn_num, 0)
        return (order, sec_name)
    return None


def normalize_tf_answer(ans: str) -> str:
    """将判断题答案标准化为 true/false"""
    ans = ans.strip().upper()
    if ans in ("√", "对", "正确", "TRUE", "YES", "T"):
        return "true"
    if ans in ("×", "X", "错", "错误", "FALSE", "NO", "F"):
        return "false"
    return ans.lower()


def strip_bold(text: str) -> str:
    """去除 Markdown 加粗标记"""
    return re.sub(r'\*\*(.+?)\*\*', r'\1', text)


def clean_text(text: str) -> str:
    """清理文本：去除首尾空白、多余空行"""
    text = text.strip()
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text


def is_section_header(line: str) -> bool:
    """判断是否为节标题（如 '一、选择题'）"""
    return bool(re.match(r'^\**\s*[一二三四五六七八九十]+[、.]\s*\S', line))


def is_question_start(line: str) -> bool:
    """判断是否为题目起始行（如 '1. xxx' 或 '1．xxx'）"""
    return bool(re.match(r'^\**\s*\d+\s*[.．]', line))


def split_by_sections(md_text: str) -> list[tuple[str, str]]:
    """将 Markdown 文本按节标题分割，返回 [(节标题, 节内容), ...]"""
    lines = md_text.split('\n')
    sections = []
    current_title = "前言"
    current_lines = []

    for line in lines:
        sec_info = extract_section_info(line)
        if sec_info:
            if current_lines:
                sections.append((current_title, '\n'.join(current_lines)))
            current_title = sec_info[1]
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_title, '\n'.join(current_lines)))

    return sections
