export type WritingStyle =
  | "专业严谨"
  | "通俗易懂"
  | "故事叙述"
  | "轻松活泼"
  | "深度分析";

export interface ArticleCreate {
  topic: string;
  purpose: string;
  audience: string;
  style: WritingStyle;
  target_length: number;
  keywords: string[];
  outline?: string;
  requirements?: string;
}

export interface Article {
  id: string;
  title: string;
  abstract: string;
  content: string;
  outline: string[];
  word_count: number;
  provider: string;
  request: ArticleCreate;
  created_at: string;
}

export interface ArticleList {
  items: Article[];
  total: number;
  skip: number;
  limit: number;
}
