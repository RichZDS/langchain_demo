import json
import re
from dataclasses import dataclass

import httpx

from app.config import settings
from app.schemas import ArticleCreate


class GenerationError(RuntimeError):
    pass


@dataclass
class GeneratedArticle:
    title: str
    abstract: str
    content: str
    outline: list[str]
    provider: str


class ArticleGenerator:
    async def generate(self, request: ArticleCreate) -> GeneratedArticle:
        if settings.ai_mode.lower() == "openai":
            if not settings.ai_api_key:
                raise GenerationError("AI_MODE=openai 时必须配置 AI_API_KEY")
            return await self._generate_with_openai(request)
        return self._generate_demo(request)

    async def _generate_with_openai(self, request: ArticleCreate) -> GeneratedArticle:
        prompt = self._build_prompt(request)
        url = f"{settings.ai_base_url.rstrip('/')}/chat/completions"
        payload = {
            "model": settings.ai_model,
            "temperature": 0.7,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "你是一名专业中文编辑。输出严格的 JSON 对象，字段必须为 "
                        "title、abstract、outline（字符串数组）、content（Markdown 全文）。"
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        }
        try:
            async with httpx.AsyncClient(timeout=90) as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                )
                response.raise_for_status()
                raw_content = response.json()["choices"][0]["message"]["content"]
            data = self._parse_json(raw_content)
            return GeneratedArticle(
                title=str(data["title"]),
                abstract=str(data["abstract"]),
                outline=[str(item) for item in data["outline"]],
                content=str(data["content"]),
                provider=settings.ai_model,
            )
        except (httpx.HTTPError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise GenerationError(f"AI 服务生成失败：{exc}") from exc

    @staticmethod
    def _parse_json(content: str) -> dict:
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip())
        return json.loads(cleaned)

    @staticmethod
    def _build_prompt(request: ArticleCreate) -> str:
        keywords = "、".join(request.keywords) or "无指定关键词"
        outline = request.outline or "请根据主题自行设计完整提纲"
        requirements = request.requirements or "无额外要求"
        return f"""
请围绕“{request.topic}”创作一篇完整中文文章。
- 写作目的：{request.purpose}
- 目标读者：{request.audience}
- 表达风格：{request.style}
- 目标长度：约 {request.target_length} 字
- 关键词：{keywords}
- 参考提纲：{outline}
- 补充要求：{requirements}

要求：标题有吸引力，摘要不超过 120 字；正文使用 Markdown 二级标题分段，
逻辑完整、信息具体、有开头和结语，不编造数据或来源。
""".strip()

    @staticmethod
    def _generate_demo(request: ArticleCreate) -> GeneratedArticle:
        topic = request.topic
        audience = request.audience
        purpose = request.purpose
        keywords = "、".join(request.keywords) or "核心方法与实践"
        outline = (
            [line.strip(" -•0123456789.、") for line in request.outline.splitlines() if line.strip()]
            if request.outline
            else ["从问题出发", "建立清晰框架", "把方法落到行动", "持续复盘优化"]
        )
        title = f"{topic}：从理解到实践的完整指南"
        sections = [
            (
                "为什么现在值得关注",
                f"谈到{topic}，真正重要的不是追逐一个新概念，而是看清它能够解决什么问题。"
                f"对于{audience}而言，最有效的起点是把目标缩小：先明确希望通过它完成什么，再判断投入是否值得。"
                f"本文以“{purpose}”为主线，帮助读者建立一套可以直接使用的思考路径。",
            ),
            (
                "先搭框架，再补细节",
                f"一篇可靠的内容需要明确的主线。可以依次回答三个问题：现状是什么、关键矛盾在哪里、"
                f"下一步如何行动。围绕{keywords}组织材料时，每一部分都应服务于主题，避免只堆概念。"
                f"框架稳定后，再加入案例、对比和必要的解释，文章会自然变得充实。",
            ),
            (
                "把方法变成可执行步骤",
                f"第一步，写下一句可验证的目标；第二步，列出读者已经知道和仍需解释的内容；"
                f"第三步，用一个最小案例验证表达是否清楚；第四步，删去与{topic}无关的段落。"
                f"这些动作看起来朴素，却能显著减少返工，也让文章从“信息集合”变成“行动指南”。",
            ),
            (
                "常见误区与修正",
                f"常见误区包括范围过大、观点没有证据、术语多于解释，以及结论无法行动。"
                f"修正方式是让每个章节只承担一个任务，并在段末回答“这对{audience}意味着什么”。"
                f"如果某个观点暂时无法验证，应明确它是判断或建议，而不是把它包装成事实。",
            ),
            (
                "结语：从一次完成到持续改进",
                f"{topic}并不存在一劳永逸的模板。更好的方式是先完成一个结构完整的版本，"
                f"再根据真实反馈修正标题、顺序和案例。只要目标清楚、结构稳定、表达诚实，"
                f"每一次迭代都会让内容更接近读者真正需要的答案。",
            ),
        ]
        content = "\n\n".join(f"## {heading}\n\n{text}" for heading, text in sections)
        if request.requirements:
            content += f"\n\n> 写作备注：已参考补充要求——{request.requirements}"
        return GeneratedArticle(
            title=title,
            abstract=f"围绕{topic}，从价值判断、内容框架、执行步骤与常见误区四个角度，给出一套面向{audience}的实用方法。",
            content=content,
            outline=outline,
            provider="demo",
        )


article_generator = ArticleGenerator()


def count_words(text: str) -> int:
    """中文按字、英文按词统计，提供接近阅读习惯的字数。"""
    return len(re.findall(r"[\u3400-\u9fff]|[A-Za-z0-9]+", text))
