<template>
  <view class="page reading-page">
    <view class="topbar">
      <view class="brand-mark" @click="scrollToLibrary">
        <image class="top-logo" src="/static/xianye-logo.png" mode="aspectFill" />
        <view>
          <view class="brand-name">闲页 SPACE</view>
          <view class="brand-subtitle">免费阅读 · AI 推荐</view>
        </view>
      </view>
      <view class="row top-actions">
        <button size="mini" @click="goCart">购物车</button>
        <button size="mini" @click="goOrders">订单</button>
        <button size="mini" @click="goLogin">{{ user ? user.loginname : "登录" }}</button>
      </view>
    </view>

    <view class="hero-shell">
      <view class="hero-copy">
        <view class="eyebrow">AI FREE READING SPACE</view>
        <view class="hero-title">闲下来翻阅书页</view>
        <view class="hero-text">用 DeepSeek、Chroma 和 LangGraph 结合你的偏好、收藏、历史和阅读进度，推荐此刻适合你的书。感兴趣就进入免费章节试读。</view>
        <view class="hero-actions row">
          <button class="primary-btn hero-button" @click="focusAiInput">让 AI 推荐</button>
          <button class="ghost-btn" @click="scrollToLibrary">进入免费书库</button>
        </view>
      </view>

      <view class="reader-card panel">
        <view class="reader-card-head">
          <image v-if="featuredBook?.image_b || featuredBook?.image_w" class="reader-logo reader-cover" :src="coverOf(featuredBook)" mode="aspectFill" />
          <image v-else class="reader-logo" src="/static/xianye-logo.png" mode="aspectFill" />
          <view>
            <view class="reader-label">今日推荐试读</view>
            <view class="reader-title">{{ featuredBook?.bname || "等待书页展开" }}</view>
          </view>
        </view>
        <view class="reader-preview">{{ featuredBook?.previewTitle || "从免费章节开始，慢慢找到自己的阅读节奏。" }}</view>
        <button class="primary-btn" :disabled="!featuredBook" @click="goDetail(featuredBook?.bid)">查看详情</button>
      </view>
    </view>

    <view class="platform-grid">
      <view class="panel ai-panel">
        <view class="section-kicker">AI 推荐</view>
        <view class="section-title">告诉闲页你想看什么</view>
        <view class="muted">主题、心情、目标都可以。比如想看春天、心动、陪伴、睡前放松，闲页会先召回候选书，再由大模型生成推荐理由。</view>
        <view class="ai-search-row">
          <input id="ai-reader-input" class="input ai-input" v-model="aiQuery" placeholder="例如：我想看温暖一点的恋爱书，适合睡前阅读" />
          <button class="primary-btn" :disabled="recommending" @click="recommendBooks">
            {{ recommending ? "推荐中..." : "生成推荐" }}
          </button>
        </view>
        <view v-if="aiAdvice" class="ai-advice">{{ aiAdvice }}</view>
        <view v-if="recommendations.length" class="recommend-list">
          <view v-for="item in recommendations" :key="item.title" class="recommend-card" @click="searchRecommendation(item.title)">
            <view class="recommend-title">{{ item.title }}</view>
            <view class="muted">{{ item.author || "作者待确认" }}</view>
            <view class="recommend-reason">{{ item.reason }}</view>
            <view class="tag-row">
              <text v-for="keyword in item.keywords || []" :key="keyword" class="tag">{{ keyword }}</text>
            </view>
          </view>
        </view>
      </view>

      <view class="panel value-panel">
        <view class="section-kicker">免费阅读</view>
        <view class="section-title">先试读，再决定</view>
        <view class="value-list">
          <view class="value-item"><text class="value-number">01</text><view>优先展示可免费阅读的温暖书、恋爱书和治愈书。</view></view>
          <view class="value-item"><text class="value-number">02</text><view>支持章节阅读、进度同步、书签、笔记和划线。</view></view>
          <view class="value-item"><text class="value-number">03</text><view>个性化推荐会用向量召回、推荐缓存和 LangGraph 流程减少重复调用。</view></view>
        </view>
      </view>
    </view>

    <view class="panel reader-space">
      <view class="space-header">
        <view>
          <view class="section-kicker">PERSONAL AI LIBRARY</view>
          <view class="section-title">我的阅读空间</view>
          <view class="muted">偏好、收藏、历史、进度和阅读标记会一起喂给 AI，用来生成更懂你的推荐。</view>
        </view>
        <button v-if="!user" class="primary-btn" @click="goLogin">登录后开启</button>
        <button v-else class="primary-btn" :disabled="personalizing" @click="loadPersonalizedRecommendations">
          {{ personalizing ? "生成中..." : "个性化推荐" }}
        </button>
      </view>

      <view v-if="user" class="reader-space-grid">
        <view class="preference-box">
          <view class="box-title">阅读偏好</view>
          <input class="input" v-model="topicsText" placeholder="偏好主题，用逗号分隔，如 恋爱,治愈,文学" />
          <input class="input" v-model="moodsText" placeholder="阅读心情，用逗号分隔，如 温暖,安静,心动" />
          <input class="input" v-model="goalText" placeholder="阅读目标，如 每晚读 20 分钟" />
          <button class="ghost-btn" @click="savePreferences">保存偏好</button>
        </view>

        <view class="summary-box">
          <view class="box-title">阅读资产</view>
          <view class="metric-row">
            <view><text class="metric">{{ favorites.length }}</text><text class="muted">收藏</text></view>
            <view><text class="metric">{{ history.length }}</text><text class="muted">历史</text></view>
            <view><text class="metric">{{ progress.length }}</text><text class="muted">进度</text></view>
          </view>
          <view v-if="progress.length" class="small-list">
            <view v-for="item in progress.slice(0, 3)" :key="item.progressId" class="mini-row" @click="continueReading(item)">
              <text>{{ item.book.bname }}</text>
              <text>{{ item.progressPercent }}%</text>
            </view>
          </view>
        </view>
      </view>

      <view v-if="personalizedAdvice" class="ai-advice">
        {{ personalizedAdvice }}
        <text v-if="recommendCache" class="cache-badge">{{ recommendCache.hit ? "缓存命中" : "新鲜生成" }}</text>
      </view>
      <view v-if="personalizedRecommendations.length" class="recommend-list personalized-list">
        <view v-for="item in personalizedRecommendations" :key="item.title" class="recommend-card" @click="searchRecommendation(item.title)">
          <view class="recommend-title">{{ item.title }}</view>
          <view class="muted">{{ item.author || "作者待确认" }}</view>
          <view class="recommend-reason">{{ item.reason }}</view>
        </view>
      </view>

      <view v-if="user" class="reader-space-grid lower-space">
        <view class="summary-box">
          <view class="box-title">最近收藏</view>
          <view v-if="favorites.length" class="small-list">
            <view v-for="item in favorites.slice(0, 4)" :key="item.favoriteId" class="mini-row" @click="goDetail(item.bid)">
              <text>{{ item.book.bname }}</text><text>查看</text>
            </view>
          </view>
          <view v-else class="muted">还没有收藏，去图书详情页点收藏吧。</view>
        </view>
        <view class="summary-box">
          <view class="box-title">最近阅读</view>
          <view v-if="history.length" class="small-list">
            <view v-for="item in history.slice(0, 4)" :key="item.historyId" class="mini-row" @click="goDetail(item.bid)">
              <text>{{ item.book.bname }}</text><text>{{ item.progressPercent }}%</text>
            </view>
          </view>
          <view v-else class="muted">开始阅读后会自动记录历史。</view>
        </view>
      </view>
    </view>

    <view id="free-library" class="section-heading">
      <view>
        <view class="section-kicker">FREE LIBRARY</view>
        <view class="section-title">免费书库</view>
      </view>
      <view class="muted">{{ freeBooks.length }} 本可阅读</view>
    </view>

    <view class="free-book-grid">
      <view v-for="book in freeBooks" :key="book.bid" class="book-card panel" @click="goDetail(book.bid)">
        <view class="book-cover">
          <image v-if="coverOf(book)" class="book-cover-image" :src="coverOf(book)" mode="aspectFill" />
          <text v-else>{{ book.bname.slice(0, 2) }}</text>
          <text class="free-badge">免费阅读</text>
        </view>
        <view class="book-name">{{ book.bname }}</view>
        <view class="muted">{{ book.author }} · {{ book.press }}</view>
        <view class="preview-title">{{ book.previewTitle || "点击查看图书详情" }}</view>
        <button class="read-btn" @click.stop="goReadOrDetail(book)">开始阅读</button>
      </view>
    </view>

    <view class="panel filter-panel">
      <view><view class="section-title">探索书库</view><view class="muted">按分类、书名或作者继续找书。</view></view>
      <scroll-view scroll-x class="category-scroll">
        <button size="mini" :class="{ active: !filters.category_id }" @click="chooseCategory('')">全部</button>
        <button v-for="category in categories" :key="category.cid" size="mini" :class="{ active: filters.category_id === category.cid }" @click="chooseCategory(category.cid)">{{ category.cname }}</button>
      </scroll-view>
      <view class="row search-row">
        <input class="input" v-model="filters.name" placeholder="按书名搜索" />
        <input class="input" v-model="filters.author" placeholder="按作者搜索" />
        <button class="primary-btn" @click="loadBooks">搜索</button>
      </view>
    </view>

    <view class="book-grid">
      <view v-for="book in books" :key="book.bid" class="compact-book panel" @click="goDetail(book.bid)">
        <view class="compact-cover">
          <image v-if="coverOf(book)" class="compact-cover-image" :src="coverOf(book)" mode="aspectFill" />
          <text v-else>{{ book.bname.slice(0, 2) }}</text>
        </view>
        <view class="compact-body"><view class="book-name">{{ book.bname }}</view><view class="muted">{{ book.author }} · {{ book.press }}</view><view class="preview-title">{{ book.previewTitle || "查看详情" }}</view></view>
        <view v-if="book.canReadFullText" class="mini-free">阅读</view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { aiApi, catalogApi, readingApi } from "../../common/api";
import { getUser, showError } from "../../common/session";

const user = ref(getUser());
const categories = ref([]);
const books = ref([]);
const recommendations = ref([]);
const personalizedRecommendations = ref([]);
const favorites = ref([]);
const history = ref([]);
const progress = ref([]);
const aiAdvice = ref("");
const personalizedAdvice = ref("");
const recommendCache = ref(null);
const aiQuery = ref("我想看温暖一点的恋爱书，适合闲下来慢慢阅读");
const topicsText = ref("");
const moodsText = ref("");
const goalText = ref("");
const recommending = ref(false);
const personalizing = ref(false);
const filters = reactive({ category_id: "", name: "", author: "", page: 1, size: 20 });

const freeBooks = computed(() => books.value.filter((book) => book.isFree || book.canReadFullText));
const featuredBook = computed(() => freeBooks.value[0] || books.value[0] || null);

onMounted(async () => {
  await Promise.all([loadCategories(), loadBooks(), loadReaderSpace()]);
});

async function loadCategories() {
  try { categories.value = await catalogApi.categories(); } catch (error) { showError(error); }
}

async function loadBooks() {
  try {
    const result = await catalogApi.books(filters);
    books.value = result.items || [];
  } catch (error) {
    showError(error);
  }
}

async function loadReaderSpace() {
  user.value = getUser();
  if (!user.value?.uid) return;
  try {
    const [preferences, favoriteResult, historyResult, progressResult] = await Promise.all([
      readingApi.preferences(user.value.uid),
      readingApi.favorites(user.value.uid),
      readingApi.history(user.value.uid),
      readingApi.progress(user.value.uid)
    ]);
    topicsText.value = preferences.topics.join(",");
    moodsText.value = preferences.moods.join(",");
    goalText.value = preferences.goal || "";
    favorites.value = favoriteResult.items || [];
    history.value = historyResult.items || [];
    progress.value = progressResult.items || [];
  } catch (error) {
    showError(error);
  }
}

async function savePreferences() {
  if (!user.value?.uid) { goLogin(); return; }
  try {
    await readingApi.savePreferences({ uid: user.value.uid, topics: splitText(topicsText.value), moods: splitText(moodsText.value), goal: goalText.value });
    uni.showToast({ title: "偏好已保存", icon: "success" });
    await loadReaderSpace();
  } catch (error) {
    showError(error);
  }
}

async function recommendBooks() {
  if (!aiQuery.value.trim()) {
    uni.showToast({ title: "先说说你想看什么", icon: "none" });
    return;
  }
  recommending.value = true;
  try {
    const result = await aiApi.recommendBooks({ query: aiQuery.value, readingGoal: "free reading" });
    recommendations.value = result.recommendations || [];
    aiAdvice.value = result.advice || "";
  } catch (error) {
    showError(error);
  } finally {
    recommending.value = false;
  }
}

async function loadPersonalizedRecommendations() {
  if (!user.value?.uid) { goLogin(); return; }
  personalizing.value = true;
  try {
    const result = await aiApi.personalizedRecommendations({ uid: user.value.uid, query: aiQuery.value });
    personalizedRecommendations.value = result.recommendations || [];
    personalizedAdvice.value = result.advice || "";
    recommendCache.value = result.cache || null;
    await loadReaderSpace();
  } catch (error) {
    showError(error);
  } finally {
    personalizing.value = false;
  }
}

function splitText(value) {
  return value.split(/[,，]/).map((item) => item.trim()).filter(Boolean);
}

function searchRecommendation(title) {
  filters.name = title;
  filters.category_id = "";
  loadBooks();
}

function chooseCategory(categoryId) {
  filters.category_id = categoryId;
  loadBooks();
}

function continueReading(item) {
  if (item.chapterId) {
    uni.navigateTo({ url: `/pages/member/reader?bid=${item.bid}&chapterId=${item.chapterId}` });
    return;
  }
  goDetail(item.bid);
}

function goReadOrDetail(book) {
  if (book.canReadFullText) {
    uni.navigateTo({ url: `/pages/member/reader?bid=${book.bid}` });
    return;
  }
  goDetail(book.bid);
}

function coverOf(book) {
  return book?.image_b || book?.image_w || "";
}

function focusAiInput() { uni.pageScrollTo({ scrollTop: 260, duration: 240 }); }
function scrollToLibrary() { uni.pageScrollTo({ selector: "#free-library", duration: 260 }); }
function goDetail(bookId) { if (bookId) uni.navigateTo({ url: `/pages/member/book-detail?bid=${bookId}` }); }
function goCart() { uni.navigateTo({ url: "/pages/member/cart" }); }
function goOrders() { uni.navigateTo({ url: "/pages/member/orders" }); }
function goLogin() { uni.navigateTo({ url: "/pages/member/login" }); }
</script>

<style scoped>
.reading-page { color: #211713; }
.topbar { display: flex; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 16px; }
.brand-mark { display: flex; align-items: center; gap: 10px; }
.top-logo { width: 48px; height: 48px; border-radius: 10px; background: rgba(255, 253, 246, 0.9); }
.brand-name { font-size: 18px; font-weight: 800; line-height: 1.25; }
.brand-subtitle, .section-kicker { color: #9a5a27; font-size: 12px; font-weight: 700; letter-spacing: 1px; line-height: 1.35; }
.top-actions { flex-wrap: wrap; justify-content: flex-end; }
.hero-shell { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(260px, 0.8fr); gap: 16px; align-items: stretch; margin-bottom: 16px; }
.hero-copy { min-height: 280px; padding: 34px; border-radius: 8px; background: linear-gradient(135deg, rgba(255, 252, 243, 0.92), rgba(248, 232, 207, 0.82)); box-shadow: inset 0 1px 0 rgba(255,255,255,0.72); display: flex; flex-direction: column; justify-content: center; }
.eyebrow { color: #9a5a27; font-size: 12px; font-weight: 700; letter-spacing: 1px; margin-bottom: 8px; }
.hero-title { font-size: 36px; font-weight: 900; line-height: 1.18; margin-bottom: 12px; }
.hero-text { max-width: 620px; color: #6d5a4c; font-size: 16px; line-height: 1.75; }
.hero-actions { margin-top: 24px; flex-wrap: wrap; }
.hero-button { min-width: 120px; }
.ghost-btn, .read-btn { border: 1px solid #d1d5db; background: #ffffff; color: #374151; box-shadow: none; }
.reader-card { display: flex; flex-direction: column; gap: 16px; justify-content: space-between; background: rgba(255, 253, 246, 0.9); }
.reader-card-head { display: flex; gap: 12px; align-items: center; }
.reader-logo { width: 76px; height: 76px; border-radius: 12px; }
.reader-cover { box-shadow: 0 6px 16px rgba(44, 28, 14, 0.14); }
.reader-label { color: #8b4a1f; font-size: 13px; font-weight: 700; }
.reader-title { font-size: 20px; font-weight: 800; line-height: 1.35; margin-top: 4px; }
.reader-preview { color: #4b5563; font-size: 14px; line-height: 1.7; }
.platform-grid, .reader-space-grid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(240px, 0.65fr); gap: 14px; margin-bottom: 18px; }
.ai-panel, .value-panel, .filter-panel, .reader-space { display: grid; gap: 12px; }
.section-heading, .space-header { display: flex; align-items: flex-end; justify-content: space-between; gap: 12px; margin: 8px 0 12px; }
.section-title { font-size: 20px; font-weight: 800; line-height: 1.35; margin-top: 4px; }
.ai-search-row { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 10px; }
.ai-input { min-width: 0; }
.ai-advice { padding: 10px 12px; border-radius: 8px; background: #f6efe6; color: #6b4423; line-height: 1.6; }
.cache-badge { display: inline-block; margin-left: 8px; padding: 2px 7px; border-radius: 999px; background: #ecfdf5; color: #047857; font-size: 12px; }
.recommend-list { display: grid; gap: 10px; }
.recommend-card { border: 1px solid #eadfcc; border-radius: 8px; padding: 12px; background: rgba(255, 253, 246, 0.86); }
.recommend-title { font-weight: 800; margin-bottom: 4px; }
.recommend-reason { color: #374151; font-size: 13px; margin-top: 8px; line-height: 1.6; }
.tag-row { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.tag { padding: 2px 6px; border-radius: 999px; background: #eef2ff; color: #3730a3; font-size: 12px; }
.value-list, .small-list { display: grid; gap: 10px; }
.value-item { display: grid; grid-template-columns: 42px 1fr; gap: 10px; align-items: start; color: #4b5563; line-height: 1.6; }
.value-number, .metric { color: #9a5a27; font-weight: 800; }
.preference-box, .summary-box { display: grid; gap: 10px; border: 1px solid #eadfcc; border-radius: 8px; padding: 12px; background: rgba(255, 253, 246, 0.84); }
.box-title { font-weight: 800; }
.metric-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.metric { display: block; font-size: 24px; }
.mini-row { display: flex; justify-content: space-between; gap: 8px; color: #374151; font-size: 13px; }
.lower-space { margin-bottom: 0; }
.free-book-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-bottom: 18px; }
.book-card { min-height: 250px; display: flex; flex-direction: column; }
.book-cover { position: relative; height: 150px; border-radius: 8px; background: #f3e8d8; color: #8b4a1f; display: flex; align-items: center; justify-content: center; font-size: 28px; font-weight: 800; margin-bottom: 10px; overflow: hidden; }
.book-cover-image, .compact-cover-image { width: 100%; height: 100%; display: block; }
.free-badge, .mini-free { border-radius: 999px; background: #ecfdf5; color: #047857; font-size: 12px; }
.free-badge { position: absolute; right: 8px; top: 8px; padding: 3px 7px; font-weight: 500; }
.book-name { font-size: 16px; font-weight: 800; line-height: 1.35; margin-bottom: 6px; }
.preview-title { color: #6b7280; font-size: 13px; margin-top: 8px; line-height: 1.6; }
.read-btn { margin-top: auto; }
.category-scroll { white-space: nowrap; }
.category-scroll button { margin-right: 8px; }
.active { background: #2563eb; color: #ffffff !important; border-color: #2563eb; }
.search-row .input { flex: 1; }
.book-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; }
.compact-book { display: grid; grid-template-columns: 64px 1fr auto; gap: 12px; align-items: center; }
.compact-cover { width: 64px; height: 86px; border-radius: 8px; background: #f3e8d8; color: #8b4a1f; display: flex; align-items: center; justify-content: center; font-weight: 800; overflow: hidden; }
.compact-body { min-width: 0; }
.mini-free { padding: 3px 8px; }
@media (max-width: 760px) {
  .topbar, .hero-shell, .platform-grid, .reader-space-grid { grid-template-columns: 1fr; }
  .topbar { display: grid; }
  .hero-copy { min-height: 0; padding: 24px; }
  .hero-title { font-size: 30px; }
  .ai-search-row { grid-template-columns: 1fr; }
}
</style>
