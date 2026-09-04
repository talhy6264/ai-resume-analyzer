from app.routers.resumes import router as resumes_router
from app.routers.jobs import router as jobs_router
from app.routers.analysis import router as analysis_router, reports_router
from app.routers.stats import router as stats_router

__all__ = ["resumes_router", "jobs_router", "analysis_router", "reports_router", "stats_router"]
