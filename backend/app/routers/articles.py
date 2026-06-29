from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.repository import article_repository
from app.schemas import Article, ArticleCreate, ArticleList, ErrorDetail
from app.services.article_generator import GenerationError, article_generator, count_words

router = APIRouter(prefix="/articles", tags=["文章"])


@router.post(
    "",
    response_model=Article,
    status_code=status.HTTP_201_CREATED,
    summary="生成一篇完整文章",
    responses={502: {"model": ErrorDetail, "description": "AI 服务调用失败"}},
)
async def create_article(payload: ArticleCreate) -> Article:
    try:
        generated = await article_generator.generate(payload)
    except GenerationError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"code": "GENERATION_FAILED", "message": str(exc)},
        ) from exc

    article = Article(
        id=str(uuid4()),
        title=generated.title,
        abstract=generated.abstract,
        content=generated.content,
        outline=generated.outline,
        word_count=count_words(generated.content),
        provider=generated.provider,
        request=payload,
        created_at=datetime.now(timezone.utc),
    )
    return await article_repository.add(article)


@router.get("", response_model=ArticleList, summary="获取生成历史")
async def list_articles(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> ArticleList:
    items, total = await article_repository.list(skip, limit)
    return ArticleList(items=items, total=total, skip=skip, limit=limit)


@router.get(
    "/{article_id}",
    response_model=Article,
    summary="获取文章详情",
    responses={404: {"model": ErrorDetail, "description": "文章不存在"}},
)
async def get_article(article_id: str) -> Article:
    article = await article_repository.get(article_id)
    if article is None:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return article


@router.delete(
    "/{article_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除一篇文章",
    responses={404: {"model": ErrorDetail, "description": "文章不存在"}},
)
async def delete_article(article_id: str) -> Response:
    if not await article_repository.delete(article_id):
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "文章不存在"})
    return Response(status_code=status.HTTP_204_NO_CONTENT)
