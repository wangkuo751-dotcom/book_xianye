<template>
  <view class="page detail-page">
    <view v-if="book" class="panel detail-panel">
      <view class="book-cover">
        <image v-if="coverOf(book)" class="book-cover-image" :src="coverOf(book)" mode="aspectFill" />
        <text v-else>{{ book.bname.slice(0, 2) }}</text>
        <text v-if="book.canReadFullText" class="free-badge">可免费阅读</text>
      </view>
      <view class="detail-body">
        <view class="title">{{ book.bname }}</view>
        <view class="muted">作者：{{ book.author }}</view>
        <view class="muted">出版社：{{ book.press }}，第 {{ book.edition }} 版</view>
        <view class="muted">页数：{{ book.pageNum }}，字数：{{ book.wordNum }}</view>
        <view v-if="book.previewTitle" class="preview-line">{{ book.previewTitle }}</view>
        <view v-if="progress" class="progress-line">
          已读 {{ progress.progressPercent }}%
          <text v-if="progress.chapter"> · {{ progress.chapter.title }} · 第 {{ progress.paragraphIndex + 1 }} 段</text>
        </view>
        <view class="meta-row">
          <text>{{ book.copyrightStatus || "test_only" }}</text>
          <text>{{ book.contentSource || "manual" }}</text>
          <text>{{ book.canReadFullText ? "全文阅读" : "试读预览" }}</text>
        </view>
        <view class="price">当前价：￥{{ book.currPrice }} <text class="muted">定价 ￥{{ book.price }}</text></view>
        <view class="row action-row">
          <button v-if="book.canReadFullText" class="primary-btn" @click="openReader">
            {{ progress?.chapterId ? "继续阅读" : "开始阅读" }}
          </button>
          <button v-else-if="book.isFree" class="primary-btn" :disabled="previewLoading" @click="loadPreview">
            {{ previewLoading ? "加载中..." : "免费试读" }}
          </button>
          <button class="ghost-btn" @click="toggleFavorite">{{ isFavorite ? "取消收藏" : "收藏" }}</button>
          <input class="input quantity-input" type="number" v-model.number="quantity" />
          <button class="primary-btn buy-btn" @click="addToCart">加入购物车</button>
        </view>
      </view>
    </view>

    <view v-if="chapters.length" class="panel chapter-panel">
      <view class="space-between">
        <view>
          <view class="section-title">章节目录</view>
          <view class="muted">选择章节进入阅读器，阅读位置会自动同步到后端。</view>
        </view>
        <button class="ghost-btn" @click="openReader">打开阅读器</button>
      </view>
      <view class="chapter-grid">
        <view
          v-for="chapter in chapters"
          :key="chapter.chapterId"
          class="chapter-card"
          :class="{ active: progress?.chapterId === chapter.chapterId }"
          @click="openReader(chapter.chapterId)"
        >
          <view class="chapter-order">第 {{ chapter.orderBy }} 章</view>
          <view class="chapter-title">{{ chapter.title }}</view>
          <view class="muted">{{ chapter.wordCount }} 字</view>
        </view>
      </view>
    </view>

    <view v-if="preview" class="panel preview-panel">
      <view class="section-title">{{ preview.previewTitle }}</view>
      <view class="muted">来自《{{ preview.bname }}》的试读片段</view>
      <view class="preview-content">{{ preview.previewContent }}</view>
    </view>
  </view>
</template>

<script setup>
import { ref } from "vue";
import { onLoad } from "@dcloudio/uni-app";
import { cartApi, catalogApi, readingApi } from "../../common/api";
import { getUser, requireUser, showError } from "../../common/session";

const book = ref(null);
const chapters = ref([]);
const preview = ref(null);
const previewLoading = ref(false);
const isFavorite = ref(false);
const progress = ref(null);
const quantity = ref(1);
const currentUser = ref(getUser());

onLoad(async (options) => {
  try {
    book.value = await catalogApi.bookDetail(options.bid);
    if (book.value.canReadFullText) {
      const chapterResult = await catalogApi.chapters(book.value.bid);
      chapters.value = chapterResult.items || [];
    }
    await loadReaderState();
  } catch (error) {
    showError(error);
  }
});

async function loadReaderState() {
  if (!currentUser.value?.uid || !book.value?.bid) return;
  try {
    const [favorites, progressResult] = await Promise.all([
      readingApi.favorites(currentUser.value.uid),
      readingApi.progress(currentUser.value.uid)
    ]);
    isFavorite.value = (favorites.items || []).some((item) => item.bid === book.value.bid);
    progress.value = (progressResult.items || []).find((item) => item.bid === book.value.bid) || null;
  } catch (error) {
    showError(error);
  }
}

async function loadPreview() {
  if (!book.value) return;
  previewLoading.value = true;
  try {
    preview.value = await catalogApi.preview(book.value.bid);
    if (currentUser.value?.uid) {
      await Promise.all([
        readingApi.addHistory({ uid: currentUser.value.uid, bid: book.value.bid, action: "preview", progressPercent: 20 }),
        readingApi.saveProgress({ uid: currentUser.value.uid, bid: book.value.bid, progressPercent: Math.max(progress.value?.progressPercent || 0, 20) })
      ]);
      await loadReaderState();
    }
  } catch (error) {
    showError(error);
  } finally {
    previewLoading.value = false;
  }
}

function openReader(chapterId = "") {
  if (!book.value?.bid) return;
  const targetChapterId = typeof chapterId === "string" ? chapterId : progress.value?.chapterId || "";
  const query = targetChapterId ? `&chapterId=${targetChapterId}` : "";
  uni.navigateTo({ url: `/pages/member/reader?bid=${book.value.bid}${query}` });
}

async function toggleFavorite() {
  const user = requireUser();
  if (!user || !book.value) return;
  currentUser.value = user;
  try {
    if (isFavorite.value) {
      await readingApi.removeFavorite(book.value.bid, user.uid);
      isFavorite.value = false;
      uni.showToast({ title: "已取消收藏", icon: "none" });
    } else {
      await readingApi.addFavorite({ uid: user.uid, bid: book.value.bid });
      isFavorite.value = true;
      uni.showToast({ title: "已收藏", icon: "success" });
    }
  } catch (error) {
    showError(error);
  }
}

async function addToCart() {
  const user = requireUser();
  if (!user || !book.value) return;
  try {
    await cartApi.add({ uid: user.uid, bid: book.value.bid, quantity: Number(quantity.value) || 1 });
    uni.showToast({ title: "已加入购物车", icon: "success" });
  } catch (error) {
    showError(error);
  }
}

function coverOf(item) {
  return item?.image_w || item?.image_b || "";
}
</script>

<style scoped>
.detail-page { color: #211713; }
.detail-panel { display: grid; grid-template-columns: 190px minmax(0, 1fr); gap: 22px; }
.book-cover { position: relative; height: 260px; border-radius: 8px; background: #f3e8d8; color: #8b4a1f; display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 800; overflow: hidden; }
.book-cover-image { width: 100%; height: 100%; display: block; }
.free-badge { position: absolute; right: 10px; top: 10px; padding: 3px 8px; border-radius: 999px; background: #ecfdf5; color: #047857; font-size: 12px; font-weight: 500; }
.detail-body { min-width: 0; }
.title { font-size: 24px; line-height: 1.3; }
.preview-line, .progress-line { display: inline-block; margin-top: 12px; margin-right: 8px; padding: 6px 10px; border-radius: 999px; background: #f6efe6; color: #8b4a1f; font-size: 13px; line-height: 1.4; }
.progress-line { background: #ecfdf5; color: #047857; }
.meta-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
.meta-row text { padding: 4px 8px; border-radius: 999px; background: #f9fafb; color: #6b7280; font-size: 12px; }
.price { color: #9a3412; font-size: 19px; font-weight: 800; margin: 18px 0; }
.action-row { align-items: center; flex-wrap: wrap; }
.quantity-input { width: 90px; }
.buy-btn { background: #2563eb; color: #ffffff; border: 1px solid #2563eb; }
.ghost-btn { border: 1px solid #d1d5db; background: #ffffff; color: #374151; box-shadow: none; }
.chapter-panel, .preview-panel { margin-top: 14px; }
.section-title { font-size: 19px; font-weight: 800; line-height: 1.35; margin-bottom: 6px; }
.chapter-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 10px; margin-top: 14px; }
.chapter-card { border: 1px solid #eadfcc; border-radius: 8px; padding: 12px; background: #fffaf3; }
.chapter-card.active { border-color: #9a5a27; background: #f6efe6; }
.chapter-order { color: #9a5a27; font-size: 12px; font-weight: 700; }
.chapter-title { font-size: 15px; font-weight: 800; line-height: 1.4; margin: 6px 0; }
.preview-content { margin-top: 14px; line-height: 1.85; color: #1f2937; white-space: pre-wrap; }
@media (max-width: 720px) {
  .detail-panel { grid-template-columns: 1fr; }
  .book-cover { height: 220px; }
}
</style>
