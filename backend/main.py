"""PyDojo API — FastAPI 入口"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import CORS_ORIGINS
from services.data_loader import load_all


app = FastAPI(title="PyDojo API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    load_all()
    print("Data loaded successfully")


@app.get("/api/health")
def health():
    return {"status": "ok"}


# 注册路由
from routers.chapters import router as chapters_router
from routers.practice import router as practice_router

app.include_router(chapters_router, prefix="/api")
app.include_router(practice_router, prefix="/api")


# 章节提交答案端点（复用 practice 的判分逻辑）
from fastapi import APIRouter, HTTPException
from models.schemas import BatchSubmission, BatchGradingResponse
from routers.practice import _grade_submission
from services.data_loader import get_chapter


@app.post("/api/chapters/{chapter_id}/submit", response_model=BatchGradingResponse)
def submit_chapter_answers(chapter_id: str, submission: BatchSubmission):
    """提交某章节的答案并获取判分结果"""
    ch = get_chapter(chapter_id)
    if not ch:
        raise HTTPException(status_code=404, detail="章节不存在")
    return _grade_submission(submission)
