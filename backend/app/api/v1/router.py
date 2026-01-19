from fastapi import APIRouter

from .projects import router as projects_router
from .results import router as results_router
from .runs import router as runs_router
from .stats import router as stats_router
from .attachments import router as attachments_router

api_router = APIRouter()

# Project management
api_router.include_router(projects_router, prefix="/projects", tags=["projects"])

# Results upload (nested under projects)
api_router.include_router(results_router, prefix="/projects", tags=["results"])

# Test runs and test cases (nested under projects)
api_router.include_router(runs_router, prefix="/projects", tags=["runs"])

# Statistics
api_router.include_router(stats_router, prefix="/projects", tags=["stats"])

# Dashboard stats at /api/v1/dashboard/stats
api_router.include_router(stats_router, prefix="/dashboard", tags=["dashboard"])

# Attachments
api_router.include_router(attachments_router, prefix="/attachments", tags=["attachments"])
