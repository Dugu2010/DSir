from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.curriculum import CurriculumNode, MasteryRecord
from app.models.learner import LearnerProfile

router = APIRouter()


class CurriculumNodeResponse(BaseModel):
    id: str
    type: str
    code: str
    name: str
    description: Optional[str] = None
    parent_id: Optional[str] = None
    children: list["CurriculumNodeResponse"] = []
    order: int
    estimated_hours: Optional[float] = None
    prerequisites: list[str] = []
    learning_objectives: list[str] = []
    tags: list[str] = []
    source_ref: Optional[dict] = None
    is_optional: bool = False
    mastery_level: Optional[str] = None
    mastery_score: Optional[float] = None


CurriculumNodeResponse.model_rebuild()


class SubjectOverview(BaseModel):
    subject_code: str
    subject_name: str
    units: list[CurriculumNodeResponse]
    total_chapters: int
    total_topics: int
    completed_chapters: int
    completed_topics: int
    mastery_percentage: float


async def get_learner(db: AsyncSession, user_id: str) -> LearnerProfile:
    result = await db.execute(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    return learner


async def get_mastery(db: AsyncSession, learner_id: str, node_id: str) -> Optional[MasteryRecord]:
    result = await db.execute(
        select(MasteryRecord).where(
            MasteryRecord.learner_id == learner_id,
            MasteryRecord.node_id == node_id
        )
    )
    return result.scalar_one_or_none()


async def build_node_response(db: AsyncSession, learner_id: str, node: CurriculumNode, include_children: bool = True) -> CurriculumNodeResponse:
    mastery = await get_mastery(db, learner_id, node.id)
    
    children = []
    if include_children and node.type in ["SUBJECT", "UNIT", "CHAPTER"]:
        children_result = await db.execute(
            select(CurriculumNode).where(
                CurriculumNode.parent_id == node.id,
                CurriculumNode.is_active == True,
            ).order_by(CurriculumNode.order)
        )
        child_nodes = children_result.scalars().all()
        for child in child_nodes:
            children.append(await build_node_response(db, learner_id, child, include_children=True))
    
    return CurriculumNodeResponse(
        id=str(node.id),
        type=node.type.value,
        code=node.code,
        name=node.name,
        description=node.description,
        parent_id=str(node.parent_id) if node.parent_id else None,
        children=children,
        order=node.order,
        estimated_hours=node.estimated_hours,
        prerequisites=node.prerequisites,
        learning_objectives=node.learning_objectives,
        tags=node.tags,
        source_ref=node.source_ref,
        is_optional=node.is_optional,
        mastery_level=mastery.level.value if mastery else "NOT_STARTED",
        mastery_score=mastery.score if mastery else 0,
    )


@router.get("/subjects")
async def get_subjects(
    board: str = "CBSE",
    class_level: int = 11,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    learner = await db.execute(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
    learner = learner.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    
    result = await db.execute(
        select(CurriculumNode).where(
            CurriculumNode.board == board,
            CurriculumNode.class_level == class_level,
            CurriculumNode.type == "SUBJECT",
            CurriculumNode.is_active == True,
        ).order_by(CurriculumNode.order)
    )
    subjects = result.scalars().all()
    
    result_list = []
    for subject in subjects:
        mastery = await get_mastery(db, learner.id, subject.id)
        
        # Count chapters and topics through the hierarchy
        units_result = await db.execute(
            select(CurriculumNode.id).where(
                CurriculumNode.parent_id == subject.id,
                CurriculumNode.type == "UNIT",
                CurriculumNode.is_active == True,
            )
        )
        unit_ids = [row[0] for row in units_result]
        
        chapters_count = 0
        topics_count = 0
        completed_chapters = 0
        
        if unit_ids:
            chapters_result = await db.execute(
                select(func.count(CurriculumNode.id)).where(
                    CurriculumNode.parent_id.in_(unit_ids),
                    CurriculumNode.type == "CHAPTER",
                    CurriculumNode.is_active == True,
                )
            )
            chapters_count = chapters_result.scalar() or 0
            
            chapter_ids_result = await db.execute(
                select(CurriculumNode.id).where(
                    CurriculumNode.parent_id.in_(unit_ids),
                    CurriculumNode.type == "CHAPTER",
                    CurriculumNode.is_active == True,
                )
            )
            chapter_ids = [row[0] for row in chapter_ids_result]
            
            if chapter_ids:
                topics_result = await db.execute(
                    select(func.count(CurriculumNode.id)).where(
                        CurriculumNode.parent_id.in_(chapter_ids),
                        CurriculumNode.type == "TOPIC",
                        CurriculumNode.is_active == True,
                    )
                )
                topics_count = topics_result.scalar() or 0
                
                completed_result = await db.execute(
                    select(func.count(MasteryRecord.id)).where(
                        MasteryRecord.learner_id == learner.id,
                        MasteryRecord.node_id.in_(chapter_ids),
                        MasteryRecord.level.in_(["PROFICIENT", "MASTERED"]),
                    )
                )
                completed_chapters = completed_result.scalar() or 0
        
        mastery = await get_mastery(db, learner.id, subject.id)
        
        result_list.append({
            "id": str(subject.id),
            "code": subject.code,
            "name": subject.name,
            "description": subject.description,
            "icon": subject.tags[0] if subject.tags else "book",
            "color": subject.tags[1] if len(subject.tags) > 1 else "hsl(155 45% 24%)",
            "order": subject.order,
            "total_chapters": chapters_count,
            "total_topics": topics_count,
            "completed_chapters": completed_chapters,
            "mastery_level": mastery.level.value if mastery else "NOT_STARTED",
            "mastery_score": mastery.score if mastery else 0,
        })
    
    return result_list


@router.get("/subjects/{subject_code}", response_model=SubjectOverview)
async def get_subject_overview(
    subject_code: str,
    board: str = "CBSE",
    class_level: int = 11,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    learner = await db.execute(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
    learner = learner.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    
    subject_result = await db.execute(
        select(CurriculumNode).where(
            CurriculumNode.code == subject_code,
            CurriculumNode.board == board,
            CurriculumNode.class_level == class_level,
            CurriculumNode.type == "SUBJECT",
            CurriculumNode.is_active == True,
        )
    )
    subject = subject_result.scalar_one_or_none()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    
    subject_response = await build_node_response(db, learner.id, subject, include_children=True)
    
    # Count chapters and topics
    units_result = await db.execute(
        select(CurriculumNode.id).where(
            CurriculumNode.parent_id == subject.id,
            CurriculumNode.type == "UNIT",
            CurriculumNode.is_active == True,
        )
    )
    unit_ids = [row[0] for row in units_result]
    
    total_chapters = 0
    total_topics = 0
    completed_chapters = 0
    completed_topics = 0
    
    if unit_ids:
        chapters_result = await db.execute(
            select(CurriculumNode).where(
                CurriculumNode.parent_id.in_(unit_ids),
                CurriculumNode.type == "CHAPTER",
                CurriculumNode.is_active == True,
            ).order_by(CurriculumNode.order)
        )
        chapters = chapters_result.scalars().all()
        
        for chapter in chapters:
            chapter_mastery = await get_mastery(db, learner.id, chapter.id)
            total_chapters += 1
            if chapter_mastery and chapter_mastery.level in ["PROFICIENT", "MASTERED"]:
                completed_chapters += 1
            
            topics_result = await db.execute(
                select(CurriculumNode).where(
                    CurriculumNode.parent_id == chapter.id,
                    CurriculumNode.type == "TOPIC",
                    CurriculumNode.is_active == True,
                ).order_by(CurriculumNode.order)
            )
            topics = topics_result.scalars().all()
            
            for topic in topics:
                topic_mastery = await get_mastery(db, learner.id, topic.id)
                total_topics += 1
                if topic_mastery and topic_mastery.level in ["PROFICIENT", "MASTERED"]:
                    completed_topics += 1
    
    subject_mastery = await get_mastery(db, learner.id, subject.id)
    
    return SubjectOverview(
        subject_code=subject.code,
        subject_name=subject.name,
        units=subject_response.children,
        total_chapters=total_chapters,
        total_topics=total_topics,
        completed_chapters=completed_chapters,
        completed_topics=completed_topics,
        mastery_percentage=subject_mastery.score if subject_mastery else 0,
    )


@router.get("/nodes/{node_id}")
async def get_curriculum_node(
    node_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    learner = await db.execute(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
    learner = learner.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    
    node_result = await db.execute(select(CurriculumNode).where(CurriculumNode.id == node_id))
    node = node_result.scalar_one_or_none()
    if not node:
        raise HTTPException(status_code=404, detail="Curriculum node not found")
    
    return await build_node_response(db, learner.id, node, include_children=True)