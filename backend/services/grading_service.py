"""判题逻辑 — 支持五种题型"""

import re
from typing import Optional


def grade_single_choice(
    user_answer: str | list[str],
    correct_answer: list[str],
    is_multi: bool = False,
) -> bool:
    """选择题判分：标准化后比较集合"""
    if isinstance(user_answer, str):
        user_list = [user_answer.strip().upper()]
    else:
        user_list = [a.strip().upper() for a in user_answer]

    correct_list = [a.strip().upper() for a in correct_answer]

    if is_multi:
        return set(user_list) == set(correct_list)
    else:
        return user_list[0] == correct_list[0] if user_list and correct_list else False


def grade_true_false(user_answer: str, correct_answer: str) -> bool:
    """判断题判分：接受多种输入格式"""
    ua = _normalize_tf(user_answer)
    ca = _normalize_tf(correct_answer)
    return ua == ca


def grade_fill_blank(
    user_answer: str | list[str],
    correct_answer: list[str],
) -> bool:
    """填空题判分：逐空比较（标准化空白和标点）"""
    if isinstance(user_answer, str):
        user_list = [user_answer]
    else:
        user_list = user_answer

    if len(user_list) != len(correct_answer):
        return False

    for ua, ca in zip(user_list, correct_answer):
        if _normalize_text(str(ua)) != _normalize_text(str(ca)):
            return False
    return True


def grade_short_answer(
    user_answer: str,
    correct_answer: str,
) -> tuple[Optional[bool], str]:
    """简答题：返回参考答案，由用户自评"""
    return (None, correct_answer)  # None → 需人工评审


def grade_coding(
    user_answer: str,
    correct_answer: str,
) -> tuple[Optional[bool], str]:
    """编程题：返回参考答案，由用户自评"""
    return (None, correct_answer)


def _normalize_tf(ans: str) -> str:
    """判断题答案标准化"""
    ans = str(ans).strip().upper()
    if ans in ("√", "对", "正确", "TRUE", "YES", "T"):
        return "true"
    if ans in ("×", "X", "错", "错误", "FALSE", "NO", "F"):
        return "false"
    return ans.lower()


def _normalize_text(text: str) -> str:
    """文本标准化：去除多余空白、统一标点"""
    text = text.strip()
    text = re.sub(r'\s+', '', text)
    # 统一中英文标点
    text = text.replace('，', ',').replace('：', ':').replace('（', '(').replace('）', ')')
    return text.lower()
