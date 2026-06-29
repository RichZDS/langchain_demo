from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers.articles import router as articles_router
from app.schemas import HealthStatus

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="根据主题、受众、风格和提纲生成完整中文文章的 RESTful API。",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(
    f"{settings.api_prefix}/health",
    response_model=HealthStatus,
    tags=["系统"],
    summary="服务健康检查",
)
async def health_check() -> HealthStatus:
    return HealthStatus(status="ok", service=settings.app_name, ai_mode=settings.ai_mode)


app.include_router(articles_router, prefix=settings.api_prefix)
