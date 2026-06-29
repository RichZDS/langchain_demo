import asyncio

from app.schemas import Article


class ArticleRepository:
    """线程安全的内存仓库；后续可无缝替换为数据库实现。"""

    def __init__(self) -> None:
        self._items: dict[str, Article] = {}
        self._lock = asyncio.Lock()

    async def add(self, article: Article) -> Article:
        async with self._lock:
            self._items[article.id] = article
        return article

    async def list(self, skip: int, limit: int) -> tuple[list[Article], int]:
        async with self._lock:
            values = sorted(
                self._items.values(),
                key=lambda item: item.created_at,
                reverse=True,
            )
            return values[skip : skip + limit], len(values)

    async def get(self, article_id: str) -> Article | None:
        async with self._lock:
            return self._items.get(article_id)

    async def delete(self, article_id: str) -> bool:
        async with self._lock:
            return self._items.pop(article_id, None) is not None


article_repository = ArticleRepository()
