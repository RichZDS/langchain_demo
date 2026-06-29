import axios from "axios";

import type { Article, ArticleCreate, ArticleList } from "./types";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api/v1",
  timeout: 100_000,
});

export async function createArticle(payload: ArticleCreate): Promise<Article> {
  const { data } = await api.post<Article>("/articles", payload);
  return data;
}

export async function listArticles(): Promise<ArticleList> {
  const { data } = await api.get<ArticleList>("/articles");
  return data;
}

export async function deleteArticle(id: string): Promise<void> {
  await api.delete(`/articles/${id}`);
}

export function getApiError(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (detail?.message) return detail.message;
    if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg;
    if (error.code === "ECONNABORTED") return "生成超时，请稍后重试";
    if (!error.response) return "无法连接后端服务，请确认 9001 端口已启动";
  }
  return "生成失败，请稍后重试";
}
