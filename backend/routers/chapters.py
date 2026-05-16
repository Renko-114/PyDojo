"""章节相关路由"""

from fastapi import APIRouter, HTTPException
from models.schemas import ChapterDetail, ChapterSummary, QuestionWithAnswer
from services.data_loader import get_index, get_chapter

router = APIRouter(tags=["chapters"])


def _to_chapter_summary(ch: dict) -> ChapterSummary:
    counts: dict[str, int] = {}
    for sec in ch.get("sections", []):
        t = sec["type"]
        counts[t] = counts.get(t, 0) + len(sec["questions"])
    return ChapterSummary(
        id=ch["id"],
        title=ch["title"],
        order=ch["order"],
        question_counts=counts,
    )


def _strip_answers(sections: list[dict]) -> list[dict]:
    """去除答案字段，仅返回题目"""
    result = []
    for sec in sections:
        qs = []
        for q in sec["questions"]:
            q_copy = {k: v for k, v in q.items()
                      if k not in ("answer", "explanation")}
            qs.append(q_copy)
        result.append({**sec, "questions": qs})
    return result


@router.get("/chapters", response_model=list[ChapterSummary])
def list_chapters():
    """返回所有章节摘要"""
    index = get_index()
    result = []
    for entry in index:
        ch = get_chapter(entry["id"])
        if ch:
            result.append(_to_chapter_summary(ch))
    return result


@router.get("/chapters/{chapter_id}", response_model=ChapterDetail)
def get_chapter_detail(chapter_id: str):
    """返回章节详情（含题目，不含答案）"""
    ch = get_chapter(chapter_id)
    if not ch:
        raise HTTPException(status_code=404, detail="章节不存在")
    return ChapterDetail(
        id=ch["id"],
        title=ch["title"],
        order=ch["order"],
        total_questions=ch["total_questions"],
        sections=_strip_answers(ch["sections"]),
    )


@router.get("/chapters/{chapter_id}/answers", response_model=dict)
def get_chapter_answers(chapter_id: str):
    """返回章节答案与解析（复习模式）"""
    ch = get_chapter(chapter_id)
    if not ch:
        raise HTTPException(status_code=404, detail="章节不存在")
    # 返回带答案的完整数据
    return ch
