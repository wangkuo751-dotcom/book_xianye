<template>
  <view class="page">
    <admin-nav active="chapters" />

    <view class="panel selector-panel">
      <view>
        <view class="title">章节管理</view>
        <view class="muted">选择一本书后维护章节标题、正文、来源链接和排序。</view>
      </view>
      <picker :range="books" range-key="bname" @change="chooseBook">
        <button>{{ selectedBookName || "选择图书" }}</button>
      </picker>
    </view>

    <view v-if="selectedBookId" class="panel form-panel">
      <view class="space-between">
        <view class="subtitle">{{ editingId ? "编辑章节" : "新增章节" }}</view>
        <button v-if="editingId" size="mini" @click="resetForm">取消编辑</button>
      </view>
      <view class="grid-form">
        <input class="input" v-model="form.title" placeholder="章节标题" />
        <input class="input" v-model.number="form.orderBy" type="number" placeholder="排序" />
        <input class="input source-input" v-model="form.sourceUrl" placeholder="内容来源链接，可留空" />
      </view>
      <textarea class="textarea" v-model="form.content" maxlength="10000" placeholder="章节正文" />
      <view class="space-between">
        <view class="muted">字数：{{ form.content.length }}</view>
        <button class="primary-btn" @click="saveChapter">{{ editingId ? "保存章节" : "添加章节" }}</button>
      </view>
    </view>

    <view v-if="selectedBookId" class="list">
      <view v-for="chapter in chapters" :key="chapter.chapterId" class="panel chapter-card">
        <view class="chapter-main">
          <view class="name">{{ chapter.orderBy }}. {{ chapter.title }}</view>
          <view class="muted">字数：{{ chapter.wordCount }} · 来源：{{ chapter.sourceUrl || "未填写" }}</view>
          <view class="excerpt">{{ chapter.content }}</view>
        </view>
        <view class="row">
          <button size="mini" @click="editChapter(chapter)">编辑</button>
          <button size="mini" class="danger-btn" @click="deleteChapter(chapter.chapterId)">删除</button>
        </view>
      </view>
    </view>

    <view v-if="selectedBookId && !chapters.length" class="panel empty">这本书还没有章节。</view>
  </view>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { onLoad } from "@dcloudio/uni-app";
import AdminNav from "./components/AdminNav.vue";
import { adminApi } from "../../common/api";
import { requireAdmin, showError } from "../../common/session";

const admin = ref(null);
const books = ref([]);
const chapters = ref([]);
const selectedBookId = ref("");
const initialBookId = ref("");
const editingId = ref("");
const form = reactive(defaultChapter());

const selectedBookName = computed(() => books.value.find((item) => item.bid === selectedBookId.value)?.bname || "");

onLoad((options) => {
  initialBookId.value = options?.bookId || "";
});

onMounted(async () => {
  admin.value = requireAdmin();
  if (!admin.value) return;
  await loadBooks();
  if (books.value.length) {
    selectedBookId.value = books.value.some((item) => item.bid === initialBookId.value) ? initialBookId.value : books.value[0].bid;
    await loadChapters();
  }
});

async function loadBooks() {
  try {
    const result = await adminApi.books({ page: 1, size: 100 });
    books.value = result.items;
  } catch (error) {
    showError(error);
  }
}

async function loadChapters() {
  if (!selectedBookId.value) return;
  try {
    const result = await adminApi.chapters(selectedBookId.value);
    chapters.value = result.items;
  } catch (error) {
    showError(error);
  }
}

async function chooseBook(event) {
  selectedBookId.value = books.value[event.detail.value].bid;
  resetForm();
  await loadChapters();
}

async function saveChapter() {
  if (!form.title.trim() || !form.content.trim()) {
    uni.showToast({ title: "请填写标题和正文", icon: "none" });
    return;
  }
  try {
    const payload = { adminId: admin.value.adminId, ...form };
    if (editingId.value) {
      await adminApi.updateChapter(selectedBookId.value, editingId.value, payload);
    } else {
      await adminApi.addChapter(selectedBookId.value, payload);
    }
    resetForm();
    await loadChapters();
  } catch (error) {
    showError(error);
  }
}

function editChapter(chapter) {
  editingId.value = chapter.chapterId;
  Object.assign(form, {
    title: chapter.title,
    content: chapter.content,
    sourceUrl: chapter.sourceUrl,
    orderBy: chapter.orderBy
  });
}

async function deleteChapter(chapterId) {
  try {
    await adminApi.deleteChapter(selectedBookId.value, chapterId, admin.value.adminId);
    if (editingId.value === chapterId) {
      resetForm();
    }
    await loadChapters();
  } catch (error) {
    showError(error);
  }
}

function resetForm() {
  editingId.value = "";
  Object.assign(form, defaultChapter());
}

function defaultChapter() {
  return {
    title: "",
    content: "",
    sourceUrl: "",
    orderBy: 0
  };
}
</script>

<style scoped>
.selector-panel,
.form-panel {
  display: grid;
  gap: 12px;
  margin-bottom: 14px;
}

.selector-panel {
  grid-template-columns: 1fr auto;
  align-items: center;
}

.subtitle {
  font-size: 18px;
  font-weight: 700;
}

.grid-form {
  display: grid;
  grid-template-columns: minmax(180px, 1fr) 100px minmax(220px, 1fr);
  gap: 10px;
}

.source-input {
  min-width: 0;
}

.textarea {
  width: 100%;
  min-height: 220px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  padding: 10px;
  background: #ffffff;
  box-sizing: border-box;
  line-height: 1.7;
}

.list {
  display: grid;
  gap: 10px;
}

.chapter-card {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
}

.chapter-main {
  min-width: 0;
  flex: 1;
}

.name {
  font-weight: 700;
}

.excerpt {
  margin-top: 8px;
  color: #374151;
  font-size: 14px;
  line-height: 1.6;
  display: -webkit-box;
  overflow: hidden;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
}

.empty {
  color: #6b7280;
}

@media (max-width: 720px) {
  .selector-panel,
  .grid-form,
  .chapter-card {
    grid-template-columns: 1fr;
  }

  .chapter-card {
    display: grid;
  }
}
</style>
