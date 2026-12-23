"""Tests for SQLAlchemy model definitions and metadata."""

import os

from app.models.base import Base
from app.models import (
    User,
    Session,
    ApiKey,
    LearnerProfile,
    CurriculumNode,
    MasteryRecord,
    Question,
    Attempt,
    MistakeRecord,
    RevisionCard,
    ReviewEvent,
    Examination,
    ExaminationQuestion,
    ExaminationResult,
    StudyPlan,
    PlanItem,
    CalendarEvent,
    AIConversation,
    AIMessage,
    ResourceDocument,
    SystemConfig,
    AuditLog,
    Lesson,
    LessonBlock,
    LessonProgress,
)


def test_all_models_importable():
    """All model classes should be importable without errors."""
    models = [
        User, Session, ApiKey, LearnerProfile,
        CurriculumNode, MasteryRecord,
        Question, Attempt, MistakeRecord,
        RevisionCard, ReviewEvent,
        Examination, ExaminationQuestion, ExaminationResult,
        StudyPlan, PlanItem, CalendarEvent,
        AIConversation, AIMessage,
        ResourceDocument, SystemConfig, AuditLog,
        Lesson, LessonBlock, LessonProgress,
    ]
    for model in models:
        assert model is not None
        assert hasattr(model, "__tablename__")


def test_base_metadata_has_all_tables():
    """Base.metadata should contain all expected tables."""
    expected_tables = {
        "users", "sessions", "api_keys", "learner_profiles",
        "curriculum_nodes", "mastery_records",
        "questions", "attempts", "mistake_records",
        "revision_cards", "review_events",
        "examinations", "examination_questions", "examination_results",
        "study_plans", "plan_items", "calendar_events",
        "ai_conversations", "ai_messages",
        "resource_documents", "system_configs", "audit_logs",
        "lessons", "lesson_blocks", "lesson_progress",
    }
    actual_tables = set(Base.metadata.tables.keys())
    missing = expected_tables - actual_tables
    assert not missing, f"Missing tables: {missing}"


def test_user_model_has_required_fields():
    """User model should have all required fields."""
    assert hasattr(User, "id")
    assert hasattr(User, "email")
    assert hasattr(User, "password_hash")
    assert hasattr(User, "name")
    assert hasattr(User, "is_active")
    assert hasattr(User, "is_verified")


def test_learner_profile_has_required_fields():
    """LearnerProfile model should have required fields."""
    assert hasattr(LearnerProfile, "user_id")
    assert hasattr(LearnerProfile, "name")
    assert hasattr(LearnerProfile, "email")
    assert hasattr(LearnerProfile, "board")
    assert hasattr(LearnerProfile, "current_class")
    assert hasattr(LearnerProfile, "academic_session")
    assert hasattr(LearnerProfile, "stream")
    assert hasattr(LearnerProfile, "subjects")
    assert hasattr(LearnerProfile, "preferences")
    assert hasattr(LearnerProfile, "onboarding_completed")


def test_curriculum_node_has_hierarchy_fields():
    """CurriculumNode should support hierarchical structure."""
    assert hasattr(CurriculumNode, "parent_id")
    assert hasattr(CurriculumNode, "children")
    assert hasattr(CurriculumNode, "type")
    assert hasattr(CurriculumNode, "code")
    assert hasattr(CurriculumNode, "name")
    assert hasattr(CurriculumNode, "order")


def test_question_has_answer_key():
    """Question should store correct_answer separately."""
    assert hasattr(Question, "correct_answer")
    assert hasattr(Question, "stem")
    assert hasattr(Question, "type")
    assert hasattr(Question, "difficulty")
    assert hasattr(Question, "marks")


def test_attempt_has_learner_and_question_links():
    """Attempt should link to learner and question."""
    assert hasattr(Attempt, "learner_id")
    assert hasattr(Attempt, "question_id")
    assert hasattr(Attempt, "response")
    assert hasattr(Attempt, "score")
    assert hasattr(Attempt, "status")


def test_mistake_record_has_category():
    """MistakeRecord should have categorization fields."""
    assert hasattr(MistakeRecord, "category")
    assert hasattr(MistakeRecord, "category_confidence")
    assert hasattr(MistakeRecord, "learner_category")
    assert hasattr(MistakeRecord, "is_resolved")
    assert hasattr(MistakeRecord, "next_review_at")


def test_revision_card_has_fsrs_state():
    """RevisionCard should store FSRS state."""
    assert hasattr(RevisionCard, "fsrs_state")
    assert hasattr(RevisionCard, "front")
    assert hasattr(RevisionCard, "back")
    assert hasattr(RevisionCard, "difficulty")


def test_examination_has_timing_fields():
    """Examination should have timing and status fields."""
    assert hasattr(Examination, "duration_minutes")
    assert hasattr(Examination, "max_marks")
    assert hasattr(Examination, "status")
    assert hasattr(Examination, "started_at")
    assert hasattr(Examination, "completed_at")
    assert hasattr(Examination, "time_remaining_seconds")


def test_enums_have_expected_values():
    """Enums should contain expected values."""
    from app.models.enums import (
        EducationBoard, SubjectCode, CurriculumNodeType, MasteryLevel,
        QuestionType, DifficultyLevel, AttemptStatus, MistakeCategory,
        ExaminationType, AITutorMode, LessonBlockType,
    )
    assert EducationBoard.CBSE == "CBSE"
    assert SubjectCode.ACCOUNTANCY == "ACCOUNTANCY"
    assert CurriculumNodeType.SUBJECT == "SUBJECT"
    assert MasteryLevel.NOT_STARTED == "NOT_STARTED"
    assert QuestionType.MCQ == "MCQ"
    assert DifficultyLevel.INTERMEDIATE == "INTERMEDIATE"
    assert AttemptStatus.IN_PROGRESS == "IN_PROGRESS"
    assert MistakeCategory.CALCULATION_ERROR == "CALCULATION_ERROR"
    assert ExaminationType.FULL_MOCK == "FULL_MOCK"
    assert AITutorMode.TEACH == "TEACH"
    assert LessonBlockType.TEXT == "TEXT"
