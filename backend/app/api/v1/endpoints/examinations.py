from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
import random

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.examination import Examination, ExaminationQuestion, ExaminationResult
from app.models.question import Question, Attempt
from app.models.mistake import MistakeRecord
from app.models.learner import LearnerProfile
from app.models.curriculum import MasteryRecord
from app.models.enums import (
    ExaminationStatus, DifficultyLevel, MistakeCategory, AttemptStatus,
    CurriculumNodeType, SubjectCode,
)
from app.api.v1.endpoints.practice import auto_grade_question, map_mistake_category

router = APIRouter()


class ExaminationCreate(BaseModel):
    type: str
    title: str
    description: Optional[str] = None
    subject_codes: list[str]
    chapter_ids: list[str] = []
    topic_ids: list[str] = []
    duration_minutes: int
    max_marks: int
    question_distribution: list[dict] = []
    difficulty_distribution: list[dict] = []
    settings: dict = {}


class ExaminationResponse(BaseModel):
    id: str
    type: str
    title: str
    description: Optional[str] = None
    subject_codes: list[str]
    chapter_ids: list[str]
    topic_ids: list[str]
    duration_minutes: int
    max_marks: int
    status: str
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    time_remaining_seconds: Optional[int] = None
    current_question_index: int
    questions: list[dict]
    settings: dict


def map_subject_breakdown(per_subject: dict) -> dict:
    subject_summary = {}
    for subj, data in per_subject.items():
        pct = round((data["score"] / data["max_score"] * 100), 2) if data["max_score"] > 0 else 0.0
        subject_summary[subj] = {
            "score": data["score"],
            "max_score": data["max_score"],
            "percentage": pct,
            "correct": data["correct"],
            "total": data["total"],
        }
    return subject_summary


@router.post("", response_model=ExaminationResponse)
async def create_examination(
    exam_data: ExaminationCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam = Examination(
        learner_id=learner.id,
        type=exam_data.type,
        title=exam_data.title,
        description=exam_data.description,
        subject_codes=exam_data.subject_codes,
        chapter_ids=exam_data.chapter_ids,
        topic_ids=exam_data.topic_ids,
        duration_minutes=exam_data.duration_minutes,
        max_marks=exam_data.max_marks,
        question_distribution=exam_data.question_distribution,
        difficulty_distribution=exam_data.difficulty_distribution,
        settings=exam_data.settings,
        status=ExaminationStatus.DRAFT.value,
    )
    db.add(exam)
    await db.commit()
    await db.refresh(exam)

    return ExaminationResponse(
        id=str(exam.id),
        type=exam.type,
        title=exam.title,
        description=exam.description,
        subject_codes=exam.subject_codes,
        chapter_ids=exam.chapter_ids,
        topic_ids=exam.topic_ids,
        duration_minutes=exam.duration_minutes,
        max_marks=exam.max_marks,
        status=exam.status,
        scheduled_at=exam.scheduled_at,
        started_at=exam.started_at,
        completed_at=exam.completed_at,
        time_remaining_seconds=exam.time_remaining_seconds,
        current_question_index=exam.current_question_index,
        questions=exam.questions,
        settings=exam.settings,
    )


@router.get("")
async def list_examinations(
    status: Optional[str] = None,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    conditions = [Examination.learner_id == learner.id]
    if status:
        conditions.append(Examination.status == status)

    result = await db.execute(
        select(Examination).where(*conditions).order_by(Examination.created_at.desc())
    )
    exams = result.scalars().all()

    return [
        {
            "id": str(e.id),
            "type": e.type,
            "title": e.title,
            "status": e.status,
            "duration_minutes": e.duration_minutes,
            "max_marks": e.max_marks,
            "scheduled_at": e.scheduled_at.isoformat() if e.scheduled_at else None,
            "started_at": e.started_at.isoformat() if e.started_at else None,
            "completed_at": e.completed_at.isoformat() if e.completed_at else None,
        }
        for e in exams
    ]


@router.get("/{exam_id}", response_model=ExaminationResponse)
async def get_examination(
    exam_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam_result = await db.execute(
        select(Examination).where(Examination.id == exam_id)
    )
    exam = exam_result.scalar_one_or_none()
    if not exam or exam.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Examination not found")

    return ExaminationResponse(
        id=str(exam.id),
        type=exam.type,
        title=exam.title,
        description=exam.description,
        subject_codes=exam.subject_codes,
        chapter_ids=exam.chapter_ids,
        topic_ids=exam.topic_ids,
        duration_minutes=exam.duration_minutes,
        max_marks=exam.max_marks,
        status=exam.status,
        scheduled_at=exam.scheduled_at,
        started_at=exam.started_at,
        completed_at=exam.completed_at,
        time_remaining_seconds=exam.time_remaining_seconds,
        current_question_index=exam.current_question_index,
        questions=exam.questions,
        settings=exam.settings,
    )


@router.post("/{exam_id}/start")
async def start_examination(
    exam_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam_result = await db.execute(
        select(Examination).where(Examination.id == exam_id)
    )
    exam = exam_result.scalar_one_or_none()
    if not exam or exam.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Examination not found")

    if exam.status not in [ExaminationStatus.DRAFT.value, ExaminationStatus.SCHEDULED.value]:
        raise HTTPException(status_code=400, detail="Examination already started or completed")

    # Auto-select questions for the exam based on distribution
    conditions = [Question.is_verified == True]
    if exam.subject_codes:
        conditions.append(Question.subject_code.in_([SubjectCode(s) for s in exam.subject_codes]))
    if exam.chapter_ids:
        conditions.append(Question.chapter_id.in_(exam.chapter_ids))
    if exam.topic_ids:
        conditions.append(Question.topic_id.in_(exam.topic_ids))

    # Determine total questions from max_marks / average marks, or use settings
    settings = exam.settings or {}
    total_questions = settings.get("total_questions")
    if not total_questions:
        # Estimate: max_marks / average 2 marks per question, min 5, max 50
        avg_marks = 2
        total_questions = max(5, min(50, exam.max_marks // avg_marks))

    selected = await db.execute(
        select(Question).where(*conditions).order_by(func.random()).limit(total_questions)
    )
    questions = selected.scalars().all()

    if not questions:
        raise HTTPException(status_code=400, detail="No questions available for this examination configuration")

    # Build question list for the exam (without correct answers)
    exam_questions = []
    for q in questions:
        exam_questions.append({
            "id": str(q.id),
            "type": q.type.value,
            "subject_code": q.subject_code.value,
            "chapter_id": str(q.chapter_id) if q.chapter_id else None,
            "topic_id": str(q.topic_id) if q.topic_id else None,
            "difficulty": q.difficulty.value,
            "marks": q.marks,
            "estimated_minutes": q.estimated_minutes,
            "stem": q.stem,
            "options": q.options,
            "hints": q.hints,
            # Do NOT include correct_answer or explanation
        })

    # Shuffle question order
    random.shuffle(exam_questions)

    now = datetime.now(timezone.utc)
    exam.status = ExaminationStatus.IN_PROGRESS.value
    exam.started_at = now
    exam.time_remaining_seconds = exam.duration_minutes * 60
    exam.current_question_index = 0
    # Store question IDs in order (JSONB)
    exam.questions = exam_questions
    # Store the ordered question IDs for grading reference
    exam.settings = {
        **settings,
        "question_ids": [str(q.id) for q in questions],
        "total_questions": len(questions),
        "auto_graded": True,
    }

    await db.commit()
    await db.refresh(exam)

    return {
        "success": True,
        "examination_id": str(exam.id),
        "started_at": now.isoformat(),
        "duration_minutes": exam.duration_minutes,
        "total_questions": len(questions),
        "questions": exam_questions,
    }


@router.post("/{exam_id}/submit")
async def submit_examination(
    exam_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
    answers: Optional[list[dict]] = None,
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam_result = await db.execute(
        select(Examination).where(Examination.id == exam_id)
    )
    exam = exam_result.scalar_one_or_none()
    if not exam or exam.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Examination not found")

    if exam.status != ExaminationStatus.IN_PROGRESS.value:
        raise HTTPException(status_code=400, detail="Examination not in progress")

    settings = exam.settings or {}
    question_ids = settings.get("question_ids", [])
    question_map = {}
    for qid in question_ids:
        q_result = await db.execute(select(Question).where(Question.id == qid))
        q = q_result.scalar_one_or_none()
        if q:
            question_map[str(q.id)] = q

    # Build answers map
    answers_map = {}
    if answers:
        for a in answers:
            answers_map[a.get("question_id")] = a.get("response", {})

    total_score = 0.0
    max_score = 0.0
    correct_count = 0
    per_subject: dict[str, dict] = {}
    per_chapter: dict[str, dict] = {}
    attempt_results = []

    for qid in question_ids:
        question = question_map.get(qid)
        if not question:
            continue
        response = answers_map.get(qid, {})
        max_score += float(question.marks)

        score, evaluation, is_correct = auto_grade_question(question, response)
        if score is not None:
            total_score += score
            if is_correct:
                correct_count += 1

        # Create attempt record
        attempt = Attempt(
            learner_id=learner.id,
            question_id=question.id,
            question_version=question.version,
            status=AttemptStatus.SUBMITTED.value,
            response=response,
            score=score,
            max_score=question.marks,
            evaluation=evaluation,
            time_spent_seconds=0,
            hints_used=0,
            attempt_number=1,
            submitted_at=datetime.now(timezone.utc),
            evaluated_at=datetime.now(timezone.utc) if score is not None else None,
        )
        db.add(attempt)
        await db.flush()

        # Create mistake record for incorrect auto-graded answers
        if score is not None and not is_correct:
            existing = await db.execute(
                select(MistakeRecord).where(
                    MistakeRecord.learner_id == learner.id,
                    MistakeRecord.question_id == question.id,
                    MistakeRecord.is_resolved == False,
                )
            )
            if not existing.scalar_one_or_none():
                mistake = MistakeRecord(
                    learner_id=learner.id,
                    question_id=question.id,
                    chapter_id=question.chapter_id,
                    topic_id=question.topic_id,
                    subject_code=question.subject_code,
                    category=map_mistake_category(question, question.subject_code.value),
                    category_confidence=0.7,
                    learner_category=None,
                    occurrence_count=1,
                    last_occurred_at=datetime.now(timezone.utc),
                    first_occurred_at=datetime.now(timezone.utc),
                    is_resolved=False,
                    next_review_at=datetime.now(timezone.utc),
                    notes=f"Incorrect in examination: {exam.title}",
                )
                db.add(mistake)

        # Subject/chapter breakdown
        subj = question.subject_code.value
        if subj not in per_subject:
            per_subject[subj] = {"score": 0.0, "max_score": 0, "correct": 0, "total": 0}
        per_subject[subj]["max_score"] += question.marks
        per_subject[subj]["total"] += 1
        if score is not None:
            per_subject[subj]["score"] += score
            if is_correct:
                per_subject[subj]["correct"] += 1

        chap = str(question.chapter_id) if question.chapter_id else "unknown"
        if chap not in per_chapter:
            per_chapter[chap] = {"score": 0.0, "max_score": 0, "correct": 0, "total": 0}
        per_chapter[chap]["max_score"] += question.marks
        per_chapter[chap]["total"] += 1
        if score is not None:
            per_chapter[chap]["score"] += score
            if is_correct:
                per_chapter[chap]["correct"] += 1

        attempt_results.append({
            "question_id": qid,
            "score": score,
            "max_score": question.marks,
            "is_correct": is_correct,
            "evaluation": evaluation,
        })

    percentage = round((total_score / max_score * 100), 2) if max_score > 0 else 0.0

    # Update mastery records for topics attempted
    for qid in question_ids:
        question = question_map.get(qid)
        if not question or not question.topic_id:
            continue
        ar = next((r for r in attempt_results if r["question_id"] == qid), None)
        if not ar:
            continue
        from app.models.enums import CurriculumNodeType
        mastery_result = await db.execute(
            select(MasteryRecord).where(
                MasteryRecord.learner_id == learner.id,
                MasteryRecord.node_id == question.topic_id,
                MasteryRecord.node_type == CurriculumNodeType.TOPIC,
            )
        )
        mastery = mastery_result.scalar_one_or_none()
        if mastery:
            mastery.evidence_count = (mastery.evidence_count or 0) + 1
            pts = 100.0 if ar["is_correct"] else 0.0
            mastery.score = round(
                (mastery.score * (mastery.evidence_count - 1) + pts) / mastery.evidence_count,
                2,
            )
            if mastery.score >= 80 and mastery.evidence_count >= 5:
                mastery.level = MasteryLevel.PROFICIENT
            elif mastery.score >= 60 and mastery.evidence_count >= 3:
                mastery.level = MasteryLevel.COMPETENT
            elif mastery.score >= 40:
                mastery.level = MasteryLevel.DEVELOPING
            else:
                mastery.level = MasteryLevel.LEARNING
            mastery.last_assessed_at = datetime.now(timezone.utc)
            mastery.next_review_at = datetime.now(timezone.utc)
        else:
            mastery = MasteryRecord(
                learner_id=learner.id,
                node_id=question.topic_id,
                node_type=CurriculumNodeType.TOPIC,
                level=MasteryLevel.LEARNING,
                score=100.0 if ar["is_correct"] else 0.0,
                evidence_count=1,
                last_assessed_at=datetime.now(timezone.utc),
                next_review_at=datetime.now(timezone.utc),
            )
            db.add(mastery)

    # Create examination result
    exam_result_obj = ExaminationResult(
        learner_id=learner.id,
        examination_id=exam.id,
        total_score=total_score,
        max_score=max_score,
        percentage=percentage,
        grade=None,
        total_questions=len(question_ids),
        correct_count=correct_count,
        wrong_count=len(question_ids) - correct_count,
        time_spent_seconds=0,
        per_subject=per_subject,
        per_chapter=per_chapter,
        attempt_results=attempt_results,
        evaluated_at=datetime.now(timezone.utc),
    )
    db.add(exam_result_obj)

    # Complete the exam
    exam.status = ExaminationStatus.COMPLETED.value
    exam.completed_at = datetime.now(timezone.utc)
    exam.time_remaining_seconds = 0

    await db.commit()
    await db.refresh(exam)
    await db.refresh(exam_result_obj)

    # Build per-subject summary with percentages
    subject_summary = map_subject_breakdown(per_subject)

    return {
        "success": True,
        "examination_id": str(exam.id),
        "status": exam.status,
        "total_score": total_score,
        "max_score": max_score,
        "percentage": percentage,
        "correct_count": correct_count,
        "wrong_count": len(question_ids) - correct_count,
        "total_questions": len(question_ids),
        "subject_breakdown": subject_summary,
        "chapter_breakdown": per_chapter,
        "attempt_results": attempt_results,
        "evaluated_at": exam_result_obj.evaluated_at.isoformat() if exam_result_obj.evaluated_at else None,
    }
