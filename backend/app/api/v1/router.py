from fastapi import APIRouter

from app.api.v1.endpoints import auth, learners, curriculum, lessons, practice, examinations, revision, mistakes, planner, ai_tutor, progress, resources, ai_infrastructure

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(learners.router, prefix="/learners", tags=["Learners"])
api_router.include_router(curriculum.router, prefix="/curriculum", tags=["Curriculum"])
api_router.include_router(lessons.router, prefix="/lessons", tags=["Lessons"])
api_router.include_router(practice.router, prefix="/practice", tags=["Practice"])
api_router.include_router(examinations.router, prefix="/examinations", tags=["Examinations"])
api_router.include_router(revision.router, prefix="/revision", tags=["Revision"])
api_router.include_router(mistakes.router, prefix="/mistakes", tags=["Mistakes"])
api_router.include_router(planner.router, prefix="/planner", tags=["Planner"])
api_router.include_router(ai_tutor.router, prefix="/ai-tutor", tags=["AI Tutor"])
api_router.include_router(progress.router, prefix="/progress", tags=["Progress"])
api_router.include_router(resources.router, prefix="/resources", tags=["Resources"])
api_router.include_router(ai_infrastructure.router, prefix="", tags=["AI Infrastructure"])