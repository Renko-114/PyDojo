"""随机练习路由"""

import random
from fastapi import APIRouter, HTTPException, Query
from models.schemas import BatchSubmission, BatchGradingResponse, GradingResult
from services.data_loader import get_all_chapters
from services.grading_service import (
    grade_single_choice, grade_true_false,
    grade_fill_blank, grade_short_answer, grade_coding,
)

router = APIRouter(tags=["practice"])

# 缓存所有题目（用于快速随机抽取）
_question_pool: list[dict] = []


def _build_pool() -> None:
    global _question_pool
    if _question_pool:
        return
    for ch in get_all_chapters().values():
        for sec in ch["sections"]:
            for q in sec["questions"]:
                q_copy = {**q}
                _question_pool.append(q_copy)


@router.get("/practice/random")
def random_practice(
    count: int = Query(10, ge=1, le=50),
    types: str = Query("", description="逗号分隔的题型过滤"),
):
    """随机抽取 N 道题"""
    _build_pool()

    type_filter = [t.strip() for t in types.split(",") if t.strip()] if types else []

    pool = _question_pool
    if type_filter:
        pool = [q for q in _question_pool if q["type"] in type_filter]

    if not pool:
        raise HTTPException(status_code=400, detail="没有匹配的题目")

    count = min(count, len(pool))
    selected = random.sample(pool, count)

    # 去除答案
    result = []
    for q in selected:
        q_clean = {k: v for k, v in q.items() if k not in ("answer", "explanation")}
        result.append(q_clean)

    return result


@router.post("/practice/submit", response_model=BatchGradingResponse)
def submit_practice(submission: BatchSubmission):
    """提交随机练习答案，返回判分结果"""
    return _grade_submission(submission)


def _grade_submission(submission: BatchSubmission) -> BatchGradingResponse:
    _build_pool()
    q_map: dict[str, dict] = {q["id"]: q for q in _question_pool}

    results: list[GradingResult] = []
    manual_count = 0
    correct_count = 0

    for ans in submission.answers:
        q = q_map.get(ans.question_id)
        if not q:
            results.append(GradingResult(
                question_id=ans.question_id,
                correct=False,
                explanation="题目未找到",
            ))
            continue

        q_type = q["type"]
        correct_ans = q.get("answer", "")
        user_ans = ans.user_answer

        if q_type == "single_choice":
            is_ok = grade_single_choice(user_ans, correct_ans, q.get("is_multi_select", False))
            results.append(GradingResult(
                question_id=ans.question_id, correct=is_ok,
                user_answer=user_ans, correct_answer=correct_ans,
                explanation=q.get("explanation"),
            ))
            if is_ok:
                correct_count += 1

        elif q_type == "true_false":
            is_ok = grade_true_false(str(user_ans), str(correct_ans))
            results.append(GradingResult(
                question_id=ans.question_id, correct=is_ok,
                user_answer=str(user_ans), correct_answer=str(correct_ans),
                explanation=q.get("explanation"),
            ))
            if is_ok:
                correct_count += 1

        elif q_type == "fill_blank":
            is_ok = grade_fill_blank(user_ans, correct_ans if isinstance(correct_ans, list) else [str(correct_ans)])
            results.append(GradingResult(
                question_id=ans.question_id, correct=is_ok,
                user_answer=user_ans, correct_answer=correct_ans,
                explanation=q.get("explanation"),
            ))
            if is_ok:
                correct_count += 1

        elif q_type == "short_answer":
            _, ref_ans = grade_short_answer(str(user_ans), str(correct_ans))
            results.append(GradingResult(
                question_id=ans.question_id, correct=None,
                user_answer=str(user_ans), correct_answer=ref_ans,
                explanation=q.get("explanation"),
            ))
            manual_count += 1

        elif q_type == "coding":
            _, ref_ans = grade_coding(str(user_ans), str(correct_ans))
            results.append(GradingResult(
                question_id=ans.question_id, correct=None,
                user_answer=str(user_ans), correct_answer=ref_ans,
                explanation=q.get("explanation"),
            ))
            manual_count += 1

    auto_total = len(submission.answers) - manual_count
    score = (correct_count / auto_total * 100) if auto_total > 0 else 0

    return BatchGradingResponse(
        total=len(submission.answers),
        correct=correct_count,
        manual_review=manual_count,
        score=round(score, 1),
        results=results,
    )
