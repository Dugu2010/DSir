import asyncio
import uuid
from datetime import datetime, timezone
from passlib.context import CryptContext

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.database import ASYNC_DATABASE_URL
from app.core.config import settings
from app.models.base import Base
from app.models.user import User
from app.models.learner import LearnerProfile
from app.models.curriculum import CurriculumNode, MasteryRecord
from app.models.lesson import Lesson, LessonBlock
from app.models.question import Question
from app.models.enums import (
    EducationBoard, SubjectCode, CurriculumNodeType, MasteryLevel,
    QuestionType, DifficultyLevel, LessonBlockType, LessonDifficulty,
    AITutorMode,
)
from app.scripts.curriculum_content import (
    get_all_subjects_meta,
    get_curriculum,
    get_questions,
    get_lesson_blocks,
    get_all_topics,
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def subject_code_to_enum(code: str) -> SubjectCode:
    return SubjectCode[code]


async def create_subject(db: AsyncSession, subject_meta: dict) -> CurriculumNode:
    subject_node = CurriculumNode(
        id=uuid.uuid4(),
        type=CurriculumNodeType.SUBJECT,
        code=subject_meta["code"],
        name=subject_meta["name"],
        board=EducationBoard.CBSE,
        class_level=subject_meta["class_level"],
        subject_code=SubjectCode(subject_meta["code"]),
        order=subject_meta["order"],
        tags=[subject_meta["icon"], subject_meta["color"]],
        is_active=True,
        version=1,
    )
    db.add(subject_node)
    await db.flush()
    print(f"Created subject: {subject_node.name}")
    return subject_node


async def create_unit(db: AsyncSession, subject_id: uuid.UUID, subject_code_enum: SubjectCode,
                      unit_data: dict, order: int) -> CurriculumNode:
    unit_node = CurriculumNode(
        id=uuid.uuid4(),
        type=CurriculumNodeType.UNIT,
        code=unit_data["code"],
        name=unit_data["name"],
        board=EducationBoard.CBSE,
        class_level=11,
        subject_code=subject_code_enum,
        parent_id=subject_id,
        order=order,
        estimated_hours=unit_data.get("periods", 20),
        is_active=True,
        version=1,
    )
    db.add(unit_node)
    await db.flush()
    return unit_node


async def create_chapter(db: AsyncSession, unit_id: uuid.UUID, subject_code_enum: SubjectCode,
                         chapter_data: dict, order: int) -> CurriculumNode:
    chapter_node = CurriculumNode(
        id=uuid.uuid4(),
        type=CurriculumNodeType.CHAPTER,
        code=chapter_data["code"],
        name=chapter_data["name"],
        board=EducationBoard.CBSE,
        class_level=11,
        subject_code=subject_code_enum,
        parent_id=unit_id,
        order=order,
        estimated_hours=chapter_data.get("periods", 8),
        is_active=True,
        version=1,
    )
    db.add(chapter_node)
    await db.flush()
    return chapter_node


async def create_topic(db: AsyncSession, chapter_id: uuid.UUID, subject_code_enum: SubjectCode,
                       topic_data: dict, order: int) -> CurriculumNode:
    topic_node = CurriculumNode(
        id=uuid.uuid4(),
        type=CurriculumNodeType.TOPIC,
        code=topic_data["code"],
        name=topic_data["name"],
        board=EducationBoard.CBSE,
        class_level=11,
        subject_code=subject_code_enum,
        parent_id=chapter_id,
        order=order,
        estimated_hours=topic_data.get("periods", 2),
        is_active=True,
        version=1,
    )
    db.add(topic_node)
    await db.flush()
    return topic_node


async def create_lesson_for_topic(db: AsyncSession, topic_node: CurriculumNode,
                                  subject_code: str, chapter_code: str, topic_code: str,
                                  order: int = 1, topic_data: dict | None = None) -> Lesson | None:
    """Create a lesson with lesson blocks for a topic if content exists."""
    blocks = get_lesson_blocks(subject_code, chapter_code, topic_code)
    if not blocks:
        return None

    learning_objectives = (topic_data or {}).get("learning_objectives", [])

    lesson = Lesson(
        id=uuid.uuid4(),
        chapter_id=topic_node.parent_id,  # lesson linked to chapter
        topic_id=topic_node.id,
        title=f"{topic_node.name} — Lesson",
        description=f"Interactive lesson on {topic_node.name}",
        learning_objectives=learning_objectives,
        prerequisites=[],
        estimated_minutes=topic_node.estimated_hours * 60 if topic_node.estimated_hours else 30,
        difficulty=LessonDifficulty.BEGINNER,
        is_published=True,
        order=order,
        version=1,
    )
    db.add(lesson)
    await db.flush()

    block_order = 1
    for block in blocks:
        lesson_block = LessonBlock(
            id=uuid.uuid4(),
            lesson_id=lesson.id,
            type=LessonBlockType.TEXT,
            title=block.get("title"),
            content=block.get("content", ""),
            content_html=None,
            order=block_order,
            block_metadata={
                "examples": block.get("examples", []),
                "formula": block.get("formula"),
                "table": block.get("table"),
                "worked_example": block.get("worked_example"),
                "limitations": block.get("limitations"),
                "note": block.get("note"),
                "answers": block.get("answers"),
            },
        )
        db.add(lesson_block)
        block_order += 1

    await db.flush()
    print(f"    Created lesson: {lesson.title} ({len(blocks)} blocks)")
    return lesson


async def seed_questions(db: AsyncSession, subject_code: str, chapter_map: dict):
    """Seed questions for a subject. chapter_map maps chapter_code -> chapter_id."""
    questions = get_questions(subject_code)
    for q in questions:
        chapter_id = chapter_map.get(q["chapter_code"])
        topic_id = None
        # We'll set topic_id to None for now since question->topic mapping needs chapter->topic lookup
        question = Question(
            id=uuid.uuid4(),
            version=1,
            type=QuestionType(q["type"]),
            subject_code=SubjectCode(subject_code),
            chapter_id=chapter_id,
            topic_id=topic_id,
            skill_ids=[],
            difficulty=DifficultyLevel(q["difficulty"]),
            marks=q["marks"],
            estimated_minutes=q["estimated_minutes"],
            stem=q["stem"],
            stem_html=None,
            options=q.get("options", []),
            correct_answer=q["correct_answer"],
            answer_specification=None,
            rubric=None,
            explanation=q.get("explanation"),
            explanation_html=None,
            hints=[],
            tags=[subject_code],
            source_ref=None,
            is_verified=True,
        )
        db.add(question)
    await db.flush()
    print(f"    Seeded {len(questions)} questions for {subject_code}")


async def seed_database():
    engine = create_async_engine(ASYNC_DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as db:
        try:
            print("Seeding database...")

            # Create subjects using curriculum content metadata
            subject_map = {}
            for subject_meta in get_all_subjects_meta():
                subject_node = await create_subject(db, subject_meta)
                subject_map[subject_meta["code"]] = subject_node

            # For each subject, create units, chapters, topics, lessons, questions
            for subject_code in subject_map:
                subject_node = subject_map[subject_code]
                subject_code_enum = SubjectCode(subject_code)
                curriculum = get_curriculum(subject_code)

                # Build chapter lookup for question seeding
                chapter_map = {}

                for unit_order, unit_data in enumerate(curriculum["units"], 1):
                    unit_node = await create_unit(
                        db, subject_node.id, subject_code_enum, unit_data, unit_order
                    )
                    print(f"  Created unit: {unit_node.name} ({subject_code})")

                    for chapter_order, chapter_data in enumerate(unit_data["chapters"], 1):
                        chapter_node = await create_chapter(
                            db, unit_node.id, subject_code_enum, chapter_data, chapter_order
                        )
                        chapter_map[chapter_data["code"]] = chapter_node.id
                        print(f"    Created chapter: {chapter_node.name} ({subject_code})")

                        for topic_order, topic_data in enumerate(chapter_data["topics"], 1):
                            topic_node = await create_topic(
                                db, chapter_node.id, subject_code_enum, topic_data, topic_order
                            )
                            print(f"      Created topic: {topic_node.name} ({subject_code})")

                            # Create lesson for this topic if content exists
                            await create_lesson_for_topic(
                                db, topic_node, subject_code,
                                chapter_data["code"], topic_data["code"], topic_order,
                                topic_data=topic_data
                            )

                # Seed questions
                await seed_questions(db, subject_code, chapter_map)

            # Create a demo user (only in DEMO_MODE)
            if settings.DEMO_MODE:
                demo_user = User(
                    id=uuid.uuid4(),
                    email="demo@dsir.app",
                    password_hash=pwd_context.hash("demo123"),
                    name="Demo Student",
                    is_active=True,
                    is_verified=True,
                )
                db.add(demo_user)
                await db.flush()

                demo_learner = LearnerProfile(
                    id=uuid.uuid4(),
                    user_id=demo_user.id,
                    name="Demo Student",
                    email="demo@dsir.app",
                    board=EducationBoard.CBSE,
                    current_class=11,
                    academic_session="2026-27",
                    stream="COMMERCE",
                    subjects=list(SubjectCode),
                    onboarding_completed=True,
                    onboarding_completed_at=datetime.now(timezone.utc),
                    preferences={
                        "theme": "system",
                        "language": "en",
                        "dailyStudyGoalMinutes": 180,
                        "preferredStudyHours": {"start": "09:00", "end": "21:00"},
                        "notifications": {
                            "enabled": True,
                            "studyReminders": True,
                            "revisionDue": True,
                            "examApproaching": True,
                            "planUpdates": True,
                            "achievements": True,
                            "email": True,
                            "push": False,
                        },
                        "aiTutor": {
                            "personality": "friendly",
                            "explanationDepth": "standard",
                            "hintStyle": "progressive",
                            "language": "en",
                            "autoSuggestHints": True,
                            "showConfidence": True,
                        },
                        "accessibility": {
                            "reducedMotion": False,
                            "highContrast": False,
                            "largeText": False,
                            "screenReaderOptimized": False,
                            "keyboardNavigation": True,
                        },
                    },
                )
                db.add(demo_learner)

                await db.commit()

                print(f"Created demo user: {demo_user.email} (password: demo123)")
                print("Database seeding completed!")

        finally:
            await db.close()
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())
