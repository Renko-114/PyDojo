"""Pydantic 数据模型"""

from pydantic import BaseModel
from typing import Optional


class ChoiceResponse(BaseModel):
    label: str
    text: str


class QuestionResponse(BaseModel):
    id: str
    type: str
    stem: str
    choices: list[ChoiceResponse] = []
    is_multi_select: bool = False
    code_block: Optional[str] = None


class QuestionWithAnswer(QuestionResponse):
    answer: Optional[str | list[str]] = None
    explanation: Optional[str] = None


class SectionResponse(BaseModel):
    order: int
    name: str
    type: str
    questions: list[QuestionResponse]


class ChapterDetail(BaseModel):
    id: str
    title: str
    order: int
    total_questions: int
    sections: list[SectionResponse]


class ChapterSummary(BaseModel):
    id: str
    title: str
    order: int
    question_counts: dict[str, int]


class AnswerSubmission(BaseModel):
    question_id: str
    user_answer: str | list[str]


class BatchSubmission(BaseModel):
    answers: list[AnswerSubmission]


class GradingResult(BaseModel):
    question_id: str
    correct: Optional[bool]  # None = 需人工评审
    user_answer: Optional[str | list[str]] = None
    correct_answer: Optional[str | list[str]] = None
    explanation: Optional[str] = None


class BatchGradingResponse(BaseModel):
    total: int
    correct: int
    manual_review: int
    score: float
    results: list[GradingResult]
