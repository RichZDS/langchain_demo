<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { message, Modal } from "ant-design-vue";

import { createArticle, deleteArticle, getApiError, listArticles } from "./api";
import type { Article, ArticleCreate, WritingStyle } from "./types";

interface ArticleSection {
  heading: string;
  paragraphs: string[];
}

const formRef = ref();
const generating = ref(false);
const historyLoading = ref(false);
const currentArticle = ref<Article | null>(null);
const history = ref<Article[]>([]);

const form = reactive<ArticleCreate>({
  topic: "",
  purpose: "知识分享",
  audience: "对主题感兴趣的普通读者",
  style: "通俗易懂",
  target_length: 1200,
  keywords: [],
  outline: "",
  requirements: "",
});

const rules = {
  topic: [
    { required: true, message: "请先告诉 AI 你想写什么", trigger: "blur" },
    { min: 2, max: 120, message: "主题长度为 2—120 个字符", trigger: "blur" },
  ],
  purpose: [{ required: true, message: "请输入写作目的", trigger: "blur" }],
  audience: [{ required: true, message: "请输入目标读者", trigger: "blur" }],
};

const styles: WritingStyle[] = ["专业严谨", "通俗易懂", "故事叙述", "轻松活泼", "深度分析"];

const guideSteps = [
  { number: "01", title: "说清主题", text: "用一句话定义要解决的问题，范围越明确，内容越扎实。" },
  { number: "02", title: "补足语境", text: "告诉 AI 写给谁看、为什么写，以及希望读者读完做什么。" },
  { number: "03", title: "约束表达", text: "选择风格、长度与关键词；需要固定结构时再提供提纲。" },
  { number: "04", title: "审阅成稿", text: "核查事实、删掉套话，并用你的经验补上最有价值的判断。" },
];

const articleSections = computed<ArticleSection[]>(() => {
  if (!currentArticle.value) return [];
  return currentArticle.value.content
    .split(/\n(?=##\s)/)
    .map((block) => {
      const lines = block.trim().split("\n");
      const headingLine = lines[0]?.startsWith("## ") ? lines.shift() : "";
      return {
        heading: headingLine?.replace(/^##\s+/, "") || "",
        paragraphs: lines.join("\n").split(/\n{2,}/).map((item) => item.trim()).filter(Boolean),
      };
    })
    .filter((section) => section.heading || section.paragraphs.length);
});

const formattedDate = (value: string) =>
  new Intl.DateTimeFormat("zh-CN", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));

async function loadHistory() {
  historyLoading.value = true;
  try {
    history.value = (await listArticles()).items;
  } catch {
    history.value = [];
  } finally {
    historyLoading.value = false;
  }
}

async function handleGenerate() {
  try {
    await formRef.value?.validate();
  } catch {
    return;
  }

  generating.value = true;
  try {
    const article = await createArticle({
      ...form,
      keywords: [...form.keywords],
      outline: form.outline?.trim() || undefined,
      requirements: form.requirements?.trim() || undefined,
    });
    currentArticle.value = article;
    await loadHistory();
    message.success("文章已生成，可以开始审阅了");
    requestAnimationFrame(() => {
      document.querySelector("#article-result")?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  } catch (error) {
    message.error(getApiError(error));
  } finally {
    generating.value = false;
  }
}

async function copyArticle() {
  if (!currentArticle.value) return;
  const text = `# ${currentArticle.value.title}\n\n${currentArticle.value.abstract}\n\n${currentArticle.value.content}`;
  try {
    await navigator.clipboard.writeText(text);
    message.success("已复制 Markdown 全文");
  } catch {
    message.error("复制失败，请手动选择正文");
  }
}

function resetForm() {
  Object.assign(form, {
    topic: "",
    purpose: "知识分享",
    audience: "对主题感兴趣的普通读者",
    style: "通俗易懂",
    target_length: 1200,
    keywords: [],
    outline: "",
    requirements: "",
  });
  formRef.value?.clearValidate();
}

function confirmDelete(article: Article) {
  Modal.confirm({
    title: "删除这篇文章？",
    content: `“${article.title}”删除后无法恢复。`,
    okText: "删除",
    cancelText: "取消",
    okButtonProps: { danger: true },
    async onOk() {
      await deleteArticle(article.id);
      if (currentArticle.value?.id === article.id) currentArticle.value = null;
      await loadHistory();
      message.success("文章已删除");
    },
  });
}

onMounted(loadHistory);
</script>

<template>
  <div class="page-shell">
    <header class="topbar">
      <a href="/" class="brand" aria-label="织文首页">
        <span class="brand-mark">织</span>
        <span>
          <strong>织文</strong>
          <small>AI ARTICLE STUDIO</small>
        </span>
      </a>
      <nav class="topnav" aria-label="主要导航">
        <a href="#writing-guide">写作指南</a>
        <a href="#generator">开始创作</a>
        <a href="http://localhost:9001/docs" target="_blank" rel="noreferrer">API 文档 ↗</a>
      </nav>
    </header>

    <main>
      <section class="hero">
        <div class="hero-kicker"><span></span> FULL ARTICLE GENERATOR</div>
        <h1>把一个念头，<br /><em>织成一篇好文章。</em></h1>
        <p>不是替你按下“完成”，而是帮你跨过空白页。给出主题与语境，获得一份结构完整、值得继续打磨的初稿。</p>
        <a class="hero-cta" href="#generator">开始构思 <span>↓</span></a>
        <div class="hero-note">
          <strong>4</strong>
          <span>步完成<br />从想法到成稿</span>
        </div>
      </section>

      <section id="writing-guide" class="guide-section">
        <div class="section-heading">
          <div>
            <span class="eyebrow">BEFORE YOU WRITE</span>
            <h2>先想清楚，再交给 AI</h2>
          </div>
          <p>高质量生成，往往不靠更长的提示词，而靠更明确的意图。</p>
        </div>
        <div class="guide-grid">
          <article v-for="step in guideSteps" :key="step.number" class="guide-card">
            <span>{{ step.number }}</span>
            <h3>{{ step.title }}</h3>
            <p>{{ step.text }}</p>
          </article>
        </div>
      </section>

      <section id="generator" class="studio-section">
        <div class="studio-intro">
          <span class="eyebrow">WRITING DESK</span>
          <h2>今天，想写点什么？</h2>
          <p>必填项只有主题。补充得越具体，初稿越接近你的真实意图。</p>
          <div class="principle">
            <span>编辑原则</span>
            <p>AI 负责铺开可能性，<br />你负责做最后的判断。</p>
          </div>
        </div>

        <div class="form-panel">
          <a-form ref="formRef" :model="form" :rules="rules" layout="vertical" @finish="handleGenerate">
            <a-form-item label="文章主题" name="topic">
              <a-input
                v-model:value="form.topic"
                size="large"
                :maxlength="120"
                placeholder="例如：普通人如何建立自己的知识系统"
                data-testid="topic-input"
              />
            </a-form-item>

            <div class="form-row">
              <a-form-item label="写作目的" name="purpose">
                <a-input v-model:value="form.purpose" size="large" placeholder="希望这篇文章达成什么？" />
              </a-form-item>
              <a-form-item label="目标读者" name="audience">
                <a-input v-model:value="form.audience" size="large" placeholder="这篇文章写给谁？" />
              </a-form-item>
            </div>

            <div class="form-row">
              <a-form-item label="表达风格">
                <a-select v-model:value="form.style" size="large" :options="styles.map((item) => ({ value: item }))" />
              </a-form-item>
              <a-form-item label="目标字数">
                <a-slider v-model:value="form.target_length" :min="300" :max="5000" :step="100" />
                <span class="length-value">约 {{ form.target_length }} 字</span>
              </a-form-item>
            </div>

            <a-form-item label="关键词" extra="输入后按回车，可添加多个关键词">
              <a-select
                v-model:value="form.keywords"
                mode="tags"
                size="large"
                :max-tag-count="5"
                placeholder="例如：信息管理、输出、复盘"
                :token-separators="[',', '，']"
              />
            </a-form-item>

            <a-collapse ghost>
              <a-collapse-panel key="advanced" header="补充提纲与特殊要求（可选）">
                <a-form-item label="参考提纲">
                  <a-textarea
                    v-model:value="form.outline"
                    :rows="4"
                    placeholder="每行一个章节；留空时由 AI 自动规划结构"
                  />
                </a-form-item>
                <a-form-item label="补充要求">
                  <a-textarea
                    v-model:value="form.requirements"
                    :rows="3"
                    placeholder="例如：不要使用夸张表达；结尾给出行动清单"
                  />
                </a-form-item>
              </a-collapse-panel>
            </a-collapse>

            <div class="form-actions">
              <a-button type="text" @click="resetForm">清空重写</a-button>
              <a-button
                type="primary"
                html-type="submit"
                size="large"
                :loading="generating"
                data-testid="generate-button"
              >
                {{ generating ? "正在组织思路…" : "生成完整文章" }}
              </a-button>
            </div>
          </a-form>
        </div>
      </section>

      <section v-if="currentArticle" id="article-result" class="result-section">
        <div class="result-toolbar">
          <div>
            <span class="eyebrow">FIRST DRAFT</span>
            <span class="result-meta">{{ currentArticle.word_count }} 字 · {{ currentArticle.provider }}</span>
          </div>
          <a-button @click="copyArticle">复制 Markdown 全文</a-button>
        </div>
        <article class="article-paper">
          <p class="article-topic">{{ currentArticle.request.topic }}</p>
          <h2>{{ currentArticle.title }}</h2>
          <p class="article-abstract">{{ currentArticle.abstract }}</p>
          <div class="article-outline">
            <span>文章脉络</span>
            <ol>
              <li v-for="item in currentArticle.outline" :key="item">{{ item }}</li>
            </ol>
          </div>
          <div class="article-content">
            <section v-for="section in articleSections" :key="section.heading">
              <h3 v-if="section.heading">{{ section.heading }}</h3>
              <p v-for="paragraph in section.paragraphs" :key="paragraph">{{ paragraph }}</p>
            </section>
          </div>
        </article>
      </section>

      <section v-if="history.length || historyLoading" class="history-section">
        <div class="section-heading compact">
          <div>
            <span class="eyebrow">RECENT WORK</span>
            <h2>最近生成</h2>
          </div>
          <span>{{ history.length }} 篇</span>
        </div>
        <a-spin :spinning="historyLoading">
          <div class="history-list">
            <article
              v-for="article in history"
              :key="article.id"
              :class="{ active: currentArticle?.id === article.id }"
              @click="currentArticle = article"
            >
              <div>
                <span>{{ formattedDate(article.created_at) }}</span>
                <h3>{{ article.title }}</h3>
                <p>{{ article.abstract }}</p>
              </div>
              <a-button type="text" danger @click.stop="confirmDelete(article)">删除</a-button>
            </article>
          </div>
        </a-spin>
      </section>
    </main>

    <footer>
      <span>织文 AI Article Studio</span>
      <p>生成只是起点，判断与表达仍然属于你。</p>
      <span>Vue · Ant Design · FastAPI</span>
    </footer>
  </div>
</template>
