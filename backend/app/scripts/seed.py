import asyncio
import json
import uuid
from datetime import datetime, timezone
from passlib.context import CryptContext

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.database import ASYNC_DATABASE_URL
from app.models.base import Base
from app.models.user import User
from app.models.learner import LearnerProfile
from app.models.curriculum import CurriculumNode
from app.models.enums import (
    EducationBoard, SubjectCode, CurriculumNodeType, MasteryLevel,
    QuestionType, DifficultyLevel, AttemptStatus, MistakeCategory,
    RevisionCardType, FSRSStateValue, ExaminationType, ExaminationStatus,
    PlanItemType, PlanItemStatus, CalendarEventType, RecurrenceFrequency,
    AITutorMode, ResourceDocumentStatus, SourceDocumentType,
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

CBSE_CLASS_11_SUBJECTS = [
    {
        "code": "ACCOUNTANCY",
        "name": "Accountancy",
        "board": EducationBoard.CBSE,
        "class_level": 11,
        "order": 1,
        "icon": "calculator",
        "color": "hsl(155 45% 24%)",
    },
    {
        "code": "BUSINESS_STUDIES",
        "name": "Business Studies",
        "board": EducationBoard.CBSE,
        "class_level": 11,
        "order": 2,
        "icon": "briefcase",
        "color": "hsl(220 60% 35%)",
    },
    {
        "code": "ECONOMICS",
        "name": "Economics",
        "board": EducationBoard.CBSE,
        "class_level": 11,
        "order": 3,
        "icon": "trending-up",
        "color": "hsl(36 55% 48%)",
    },
    {
        "code": "ENGLISH_CORE",
        "name": "English Core",
        "board": EducationBoard.CBSE,
        "class_level": 11,
        "order": 4,
        "icon": "book-open",
        "color": "hsl(280 50% 40%)",
    },
    {
        "code": "COMPUTER_SCIENCE",
        "name": "Computer Science",
        "board": EducationBoard.CBSE,
        "class_level": 11,
        "order": 5,
        "icon": "code",
        "color": "hsl(180 50% 35%)",
    },
]

# Official CBSE Class XI 2026-27 Accountancy Curriculum
# Source: https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Accountancy_SecP2_2026-27.pdf
# Theory Units: 1. Theoretical Framework (12 marks), 2. Accounting Process (44 marks), 3. Financial Statements (24 marks)
# Project Work: 20 marks
# Bills of Exchange is NOT in Class XI - it's in Class XII
# Computerised Accounting is a project component, not a separate unit

ACCOUNTANCY_CURRICULUM = {
    "code": "ACCOUNTANCY",
    "name": "Accountancy",
    "units": [
        {
            "code": "UNIT_1",
            "name": "Theoretical Framework",
            "marks": 12,
            "periods": 25,
            "chapters": [
                {
                    "code": "CH_1",
                    "name": "Introduction to Accounting",
                    "topics": [
                        {"code": "T_1_1", "name": "Meaning and Objectives of Accounting"},
                        {"code": "T_1_2", "name": "Accounting Information Users"},
                        {"code": "T_1_3", "name": "Basic Accounting Terms"},
                        {"code": "T_1_4", "name": "Accounting Equation"},
                    ],
                },
                {
                    "code": "CH_2",
                    "name": "Theory Base of Accounting",
                    "topics": [
                        {"code": "T_2_1", "name": "Generally Accepted Accounting Principles (GAAP)"},
                        {"code": "T_2_2", "name": "Accounting Standards"},
                        {"code": "T_2_3", "name": "Bases of Accounting"},
                        {"code": "T_2_4", "name": "Accounting Concepts and Conventions"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_2",
            "name": "Accounting Process",
            "marks": 44,
            "periods": 95,
            "chapters": [
                {
                    "code": "CH_3",
                    "name": "Recording of Business Transactions",
                    "topics": [
                        {"code": "T_3_1", "name": "Vouchers and Source Documents"},
                        {"code": "T_3_2", "name": "Journal Entries"},
                        {"code": "T_3_3", "name": "Ledger Posting"},
                        {"code": "T_3_4", "name": "Trial Balance"},
                    ],
                },
                {
                    "code": "CH_4",
                    "name": "Bank Reconciliation Statement",
                    "topics": [
                        {"code": "T_4_1", "name": "Meaning and Need"},
                        {"code": "T_4_2", "name": "Preparation of BRS"},
                        {"code": "T_4_3", "name": "Adjusted Cash Book"},
                    ],
                },
                {
                    "code": "CH_5",
                    "name": "Depreciation, Provisions and Reserves",
                    "topics": [
                        {"code": "T_5_1", "name": "Concept of Depreciation"},
                        {"code": "T_5_2", "name": "Methods of Depreciation (SLM, WDV)"},
                        {"code": "T_5_3", "name": "Provisions and Reserves"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_3",
            "name": "Financial Statements of Sole Proprietorship",
            "marks": 24,
            "periods": 50,
            "chapters": [
                {
                    "code": "CH_7",
                    "name": "Financial Statements",
                    "topics": [
                        {"code": "T_7_1", "name": "Trading and Profit & Loss Account"},
                        {"code": "T_7_2", "name": "Balance Sheet"},
                        {"code": "T_7_3", "name": "Adjustments in Financial Statements"},
                        {"code": "T_7_4", "name": "Preparation with Adjustments"},
                    ],
                },
                {
                    "code": "CH_8",
                    "name": "Accounts from Incomplete Records",
                    "topics": [
                        {"code": "T_8_1", "name": "Single Entry System"},
                        {"code": "T_8_2", "name": "Ascertainment of Profit"},
                        {"code": "T_8_3", "name": "Preparation of Financial Statements"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_4",
            "name": "Project Work (Computerised Accounting)",
            "marks": 20,
            "periods": 20,
            "chapters": [
                {
                    "code": "CH_9",
                    "name": "Computerised Accounting System (Project Work)",
                    "topics": [
                        {"code": "T_9_1", "name": "Introduction to CAS"},
                        {"code": "T_9_2", "name": "Accounting Software"},
                        {"code": "T_9_3", "name": "Database Concepts"},
                    ],
                },
            ],
        },
    ],
}

# Placeholder curricula for other subjects - to be populated with official syllabus
OTHER_SUBJECTS_CURRICULUM = {
    "BUSINESS_STUDIES": {
        "code": "BUSINESS_STUDIES",
        "name": "Business Studies",
        "units": [
            {"code": "UNIT_1", "name": "Nature and Purpose of Business", "chapters": []},
            {"code": "UNIT_2", "name": "Forms of Business Organisations", "chapters": []},
            {"code": "UNIT_3", "name": "Private, Public and Global Enterprises", "chapters": []},
            {"code": "UNIT_4", "name": "Business Services", "chapters": []},
            {"code": "UNIT_5", "name": "Emerging Modes of Business", "chapters": []},
            {"code": "UNIT_6", "name": "Social Responsibility and Business Ethics", "chapters": []},
        ],
    },
    "ECONOMICS": {
        "code": "ECONOMICS",
        "name": "Economics",
        "units": [
            {"code": "UNIT_1", "name": "Introduction to Microeconomics", "chapters": []},
            {"code": "UNIT_2", "name": "Consumer Equilibrium and Demand", "chapters": []},
            {"code": "UNIT_3", "name": "Producer Behaviour and Supply", "chapters": []},
            {"code": "UNIT_4", "name": "Forms of Market and Price Determination", "chapters": []},
            {"code": "UNIT_5", "name": "Simple Applications of Demand and Supply", "chapters": []},
        ],
    },
    "ENGLISH_CORE": {
        "code": "ENGLISH_CORE",
        "name": "English Core",
        "units": [
            {"code": "UNIT_1", "name": "Reading Comprehension", "chapters": []},
            {"code": "UNIT_2", "name": "Creative Writing Skills", "chapters": []},
            {"code": "UNIT_3", "name": "Literature - Hornbill", "chapters": []},
            {"code": "UNIT_4", "name": "Literature - Snapshots", "chapters": []},
        ],
    },
    "COMPUTER_SCIENCE": {
        "code": "COMPUTER_SCIENCE",
        "name": "Computer Science",
        "units": [
            {"code": "UNIT_1", "name": "Computer Systems and Organisation", "chapters": []},
            {"code": "UNIT_2", "name": "Computational Thinking and Programming", "chapters": []},
            {"code": "UNIT_3", "name": "Data Management", "chapters": []},
            {"code": "UNIT_4", "name": "Society, Law and Ethics", "chapters": []},
        ],
    },
}

async def seed_database():
    engine = create_async_engine(ASYNC_DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as db:
        try:
            print("Seeding database...")
            
            # Create subjects
            subject_map = {}
            for subject_data in CBSE_CLASS_11_SUBJECTS:
                subject_node = CurriculumNode(
                    id=uuid.uuid4(),
                    type=CurriculumNodeType.SUBJECT,
                    code=subject_data["code"],
                    name=subject_data["name"],
                    board=subject_data["board"],
                    class_level=subject_data["class_level"],
                    subject_code=SubjectCode(subject_data["code"]),
                    order=subject_data["order"],
                    tags=[subject_data["icon"], subject_data["color"]],
                    is_active=True,
                    version=1,
                )
                db.add(subject_node)
                await db.flush()
                subject_map[subject_data["code"]] = subject_node
                print(f"Created subject: {subject_node.name}")
            
            # Create Accountancy curriculum (official CBSE 2026-27)
            accountancy_subject = subject_map.get("ACCOUNTANCY")
            if accountancy_subject:
                for unit_data in ACCOUNTANCY_CURRICULUM["units"]:
                    unit_node = CurriculumNode(
                        id=uuid.uuid4(),
                        type=CurriculumNodeType.UNIT,
                        code=unit_data["code"],
                        name=unit_data["name"],
                        board=EducationBoard.CBSE,
                        class_level=11,
                        subject_code=SubjectCode.ACCOUNTANCY,
                        parent_id=accountancy_subject.id,
                        order=ACCOUNTANCY_CURRICULUM["units"].index(unit_data) + 1,
                        is_active=True,
                        version=1,
                    )
                    db.add(unit_node)
                    await db.flush()
                    print(f"Created unit: {unit_node.name}")
                    
                    for chapter_data in unit_data["chapters"]:
                        chapter_node = CurriculumNode(
                            id=uuid.uuid4(),
                            type=CurriculumNodeType.CHAPTER,
                            code=chapter_data["code"],
                            name=chapter_data["name"],
                            board=EducationBoard.CBSE,
                            class_level=11,
                            subject_code=SubjectCode.ACCOUNTANCY,
                            parent_id=unit_node.id,
                            order=unit_data["chapters"].index(chapter_data) + 1,
                            estimated_hours=8,
                            is_active=True,
                            version=1,
                        )
                        db.add(chapter_node)
                        await db.flush()
                        print(f"  Created chapter: {chapter_node.name}")
                        
                        for topic_data in chapter_data["topics"]:
                            topic_node = CurriculumNode(
                                id=uuid.uuid4(),
                                type=CurriculumNodeType.TOPIC,
                                code=topic_data["code"],
                                name=topic_data["name"],
                                board=EducationBoard.CBSE,
                                class_level=11,
                                subject_code=SubjectCode.ACCOUNTANCY,
                                parent_id=chapter_node.id,
                                order=chapter_data["topics"].index(topic_data) + 1,
                                estimated_hours=2,
                                is_active=True,
                                version=1,
                            )
                            db.add(topic_node)
                            print(f"    Created topic: {topic_node.name}")
            
            # Create placeholder curricula for other subjects
            for subject_code, curriculum_data in OTHER_SUBJECTS_CURRICULUM.items():
                subject_node = subject_map.get(subject_code)
                if subject_node:
                    for unit_data in curriculum_data["units"]:
                        unit_node = CurriculumNode(
                            id=uuid.uuid4(),
                            type=CurriculumNodeType.UNIT,
                            code=unit_data["code"],
                            name=unit_data["name"],
                            board=EducationBoard.CBSE,
                            class_level=11,
                            subject_code=SubjectCode(subject_code),
                            parent_id=subject_node.id,
                            order=curriculum_data["units"].index(unit_data) + 1,
                            is_active=True,
                            version=1,
                        )
                        db.add(unit_node)
                        await db.flush()
                        print(f"Created unit: {unit_node.name} for {subject_code}")
                        
                        # Add placeholder chapters if any
                        for chapter_data in unit_data.get("chapters", []):
                            chapter_node = CurriculumNode(
                                id=uuid.uuid4(),
                                type=CurriculumNodeType.CHAPTER,
                                code=chapter_data["code"],
                                name=chapter_data["name"],
                                board=EducationBoard.CBSE,
                                class_level=11,
                                subject_code=SubjectCode(subject_code),
                                parent_id=unit_node.id,
                                order=unit_data["chapters"].index(chapter_data) + 1,
                                estimated_hours=8,
                                is_active=True,
                                version=1,
                            )
                            db.add(chapter_node)
                            print(f"  Created chapter: {chapter_node.name}")
            
            # Create a demo user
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
                subjects=[
                    SubjectCode.ACCOUNTANCY,
                    SubjectCode.BUSINESS_STUDIES,
                    SubjectCode.ECONOMICS,
                    SubjectCode.ENGLISH_CORE,
                    SubjectCode.COMPUTER_SCIENCE,
                ],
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