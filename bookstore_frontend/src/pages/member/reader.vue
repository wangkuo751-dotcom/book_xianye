<template>
  <view class="page reader-page" :class="readerThemeClass">
    <view class="reader-top">
      <button size="mini" class="ghost-btn" @click="goBack">返回</button>
      <view class="reader-title-box">
        <view class="reader-book">{{ book?.bname || "闲页阅读器" }}</view>
        <view class="muted">{{ currentChapter?.title || "正在加载章节" }}</view>
      </view>
      <button size="mini" class="primary-btn" :disabled="saving" @click="saveCurrentProgress">
        {{ saving ? "保存中" : "保存进度" }}
      </button>
    </view>

    <view v-if="loading" class="panel empty-panel">正在打开书页...</view>

    <view v-else class="reader-layout">
      <view class="panel chapter-sidebar">
        <view class="sidebar-title">目录</view>
        <view
          v-for="chapter in chapters"
          :key="chapter.chapterId"
          class="chapter-row"
          :class="{ active: chapter.chapterId === currentChapterId }"
          @click="openChapter(chapter.chapterId)"
        >
          <text>{{ chapter.orderBy }}.</text>
          <text>{{ chapter.title }}</text>
        </view>
      </view>

      <view class="panel content-panel">
        <view class="reader-settings">
          <view class="settings-title">阅读设置</view>
          <view class="setting-group">
            <text class="setting-label">字号</text>
            <button
              v-for="option in fontSizeOptions"
              :key="option.value"
              size="mini"
              :class="{ selected: readerSettings.fontSize === option.value }"
              @click="setFontSize(option.value)"
            >
              {{ option.label }}
            </button>
          </view>
          <view class="setting-group">
            <text class="setting-label">背景</text>
            <button
              v-for="option in themeOptions"
              :key="option.value"
              size="mini"
              :class="{ selected: readerSettings.theme === option.value }"
              @click="setTheme(option.value)"
            >
              {{ option.label }}
            </button>
            <button size="mini" class="ghost-btn" @click="toggleNightMode">夜间模式</button>
          </view>
        </view>

        <view class="chapter-nav">
          <button size="mini" class="ghost-btn" :disabled="currentChapterIndex <= 0" @click="openByOffset(-1)">上一章</button>
          <view class="progress-pill">已读 {{ progressPercent }}% · 段落 {{ activeParagraphIndex + 1 }}</view>
          <button size="mini" class="ghost-btn" :disabled="currentChapterIndex >= chapters.length - 1" @click="openByOffset(1)">下一章</button>
        </view>
        <view class="progress-bar" aria-label="阅读进度">
          <view class="progress-fill" :style="progressBarStyle"></view>
        </view>

        <view class="chapter-title">{{ currentChapter?.title }}</view>
        <view class="chapter-meta">点击段落可定位阅读位置，也可对当前段落加书签、写笔记或划线。</view>

        <view class="paragraph-list">
          <view
            v-for="(paragraph, index) in paragraphs"
            :key="index"
            class="paragraph"
            :class="[
              { active: index === activeParagraphIndex, highlighted: isHighlighted(index), 'jump-focus': index === focusedParagraphIndex },
              highlightColorClass(index)
            ]"
            :style="paragraphStyle"
            @click="selectParagraph(index)"
          >
            {{ paragraph }}
          </view>
        </view>
      </view>

      <view class="panel mark-panel">
        <view class="sidebar-title">阅读标记</view>
        <view class="current-pick">当前：第 {{ activeParagraphIndex + 1 }} 段</view>
        <input class="input" v-model="bookmarkNote" placeholder="书签备注，可不填" />
        <button class="primary-btn" @click="addBookmark">添加书签</button>

        <textarea class="textarea" v-model="noteText" placeholder="写一条这一段的读书笔记" />
        <button class="ghost-btn" @click="addNote">保存笔记</button>

        <view class="color-row">
          <button size="mini" :class="{ selected: highlightColor === 'warm' }" @click="highlightColor = 'warm'">暖黄</button>
          <button size="mini" :class="{ selected: highlightColor === 'green' }" @click="highlightColor = 'green'">清绿</button>
          <button size="mini" :class="{ selected: highlightColor === 'blue' }" @click="highlightColor = 'blue'">浅蓝</button>
        </view>
        <button class="ghost-btn" @click="addHighlight">给当前段落划线</button>

        <view class="mark-list">
          <view class="mark-title">书签</view>
          <view v-if="!bookmarks.length" class="muted">还没有书签</view>
          <view v-for="item in bookmarks" :key="item.bookmarkId" class="mark-item" @click="jumpToMark(item)">
            <view>第 {{ item.paragraphIndex + 1 }} 段 · {{ item.chapter?.title }}</view>
            <text class="muted">{{ item.note || "无备注" }}</text>
            <button size="mini" @click.stop="removeBookmark(item.bookmarkId)">删除</button>
          </view>

          <view class="mark-title">笔记</view>
          <view v-if="!notes.length" class="muted">还没有笔记</view>
          <view v-for="item in notes" :key="item.noteId" class="mark-item" @click="jumpToMark(item)">
            <view>第 {{ item.paragraphIndex + 1 }} 段</view>
            <template v-if="editingNoteId === item.noteId">
              <textarea class="textarea" v-model="editingNoteText" />
              <view class="row">
                <button size="mini" class="primary-btn" @click.stop="saveEditedNote(item.noteId)">保存</button>
                <button size="mini" @click.stop="cancelEditNote">取消</button>
              </view>
            </template>
            <template v-else>
              <text>{{ item.note }}</text>
              <view class="row">
                <button size="mini" @click.stop="startEditNote(item)">编辑</button>
                <button size="mini" @click.stop="removeNote(item.noteId)">删除</button>
              </view>
            </template>
          </view>

          <view class="mark-title">划线</view>
          <view v-if="!highlights.length" class="muted">还没有划线</view>
          <view v-for="item in highlights" :key="item.highlightId" class="mark-item" @click="jumpToMark(item)">
            <view>第 {{ item.paragraphIndex + 1 }} 段 · {{ item.color }}</view>
            <text>{{ item.selectedText }}</text>
            <button size="mini" @click.stop="removeHighlight(item.highlightId)">删除</button>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, reactive, ref } from "vue";
import { onLoad } from "@dcloudio/uni-app";
import { catalogApi, readingApi } from "../../common/api";
import { getUser, requireUser, showError } from "../../common/session";

const book = ref(null);
const chapters = ref([]);
const currentChapter = ref(null);
const currentChapterId = ref("");
const activeParagraphIndex = ref(0);
const progressPercent = ref(0);
const bookmarks = ref([]);
const notes = ref([]);
const highlights = ref([]);
const bookmarkNote = ref("");
const noteText = ref("");
const highlightColor = ref("warm");
const loading = ref(true);
const saving = ref(false);
const user = ref(getUser());
const focusedParagraphIndex = ref(-1);
const editingNoteId = ref("");
const editingNoteText = ref("");
const READER_SETTINGS_KEY = "xianye_reader_settings";
const readerSettings = reactive(loadReaderSettings());
let autoSaveTimer = null;
let focusTimer = null;

const fontSizeOptions = [
  { label: "小", value: "small", size: 15 },
  { label: "中", value: "medium", size: 17 },
  { label: "大", value: "large", size: 19 },
  { label: "特大", value: "xlarge", size: 21 }
];
const themeOptions = [
  { label: "纸色", value: "paper" },
  { label: "暖黄", value: "warm" },
  { label: "清绿", value: "green" },
  { label: "夜间", value: "night" }
];

const currentChapterIndex = computed(() => chapters.value.findIndex((chapter) => chapter.chapterId === currentChapterId.value));
const paragraphs = computed(() => splitParagraphs(currentChapter.value?.content || ""));
const readerThemeClass = computed(() => `theme-${readerSettings.theme}`);
const paragraphStyle = computed(() => {
  const fontSize = fontSizeOptions.find((item) => item.value === readerSettings.fontSize)?.size || 17;
  return { fontSize: `${fontSize}px` };
});
const progressBarStyle = computed(() => ({ width: `${progressPercent.value}%` }));

onLoad(async (options) => {
  try {
    const bid = options.bid;
    book.value = await catalogApi.bookDetail(bid);
    const chapterResult = await catalogApi.chapters(bid);
    chapters.value = chapterResult.items || [];
    await loadReaderState(bid);
    const firstChapterId = options.chapterId || currentChapterId.value || chapters.value[0]?.chapterId;
    if (firstChapterId) {
      await openChapter(firstChapterId, false);
    }
  } catch (error) {
    showError(error);
  } finally {
    loading.value = false;
  }
});

async function loadReaderState(bid = book.value?.bid) {
  if (!user.value?.uid || !bid) return;
  try {
    const [progressResult, bookmarkResult, noteResult, highlightResult] = await Promise.all([
      readingApi.progress(user.value.uid),
      readingApi.bookmarks(user.value.uid, bid),
      readingApi.notes(user.value.uid, bid),
      readingApi.highlights(user.value.uid, bid)
    ]);
    const progress = (progressResult.items || []).find((item) => item.bid === bid);
    if (progress?.chapterId) {
      currentChapterId.value = progress.chapterId;
      activeParagraphIndex.value = progress.paragraphIndex || 0;
      progressPercent.value = progress.progressPercent || 0;
    }
    bookmarks.value = bookmarkResult.items || [];
    notes.value = noteResult.items || [];
    highlights.value = highlightResult.items || [];
  } catch (error) {
    showError(error);
  }
}

async function openChapter(chapterId, shouldSave = true) {
  if (!book.value?.bid || !chapterId) return;
  try {
    currentChapter.value = await catalogApi.chapter(book.value.bid, chapterId);
    currentChapterId.value = chapterId;
    activeParagraphIndex.value = clampParagraph(activeParagraphIndex.value);
    progressPercent.value = calcProgressPercent();
    if (shouldSave) await saveCurrentProgress(false);
  } catch (error) {
    showError(error);
  }
}

async function openByOffset(offset) {
  const target = chapters.value[currentChapterIndex.value + offset];
  if (target) {
    activeParagraphIndex.value = 0;
    await openChapter(target.chapterId);
  }
}

async function selectParagraph(index) {
  activeParagraphIndex.value = index;
  progressPercent.value = calcProgressPercent();
  scheduleAutoSave();
}

async function saveCurrentProgress(showToast = true) {
  const currentUser = requireUser();
  if (!currentUser || !book.value || !currentChapterId.value) return;
  if (saving.value) return;
  user.value = currentUser;
  saving.value = true;
  try {
    progressPercent.value = calcProgressPercent();
    await readingApi.saveProgress({
      uid: currentUser.uid,
      bid: book.value.bid,
      chapterId: currentChapterId.value,
      paragraphIndex: activeParagraphIndex.value,
      progressPercent: progressPercent.value
    });
    await readingApi.addHistory({
      uid: currentUser.uid,
      bid: book.value.bid,
      action: "read",
      progressPercent: progressPercent.value
    });
    if (showToast) uni.showToast({ title: "进度已保存", icon: "success" });
  } catch (error) {
    showError(error);
  } finally {
    saving.value = false;
  }
}

function scheduleAutoSave() {
  if (autoSaveTimer) clearTimeout(autoSaveTimer);
  autoSaveTimer = setTimeout(() => {
    saveCurrentProgress(false);
  }, 800);
}

async function addBookmark() {
  const currentUser = requireUser();
  if (!currentUser) return;
  try {
    await readingApi.addBookmark({
      uid: currentUser.uid,
      bid: book.value.bid,
      chapterId: currentChapterId.value,
      paragraphIndex: activeParagraphIndex.value,
      note: bookmarkNote.value
    });
    bookmarkNote.value = "";
    await loadReaderState();
  } catch (error) {
    showError(error);
  }
}

async function addNote() {
  const currentUser = requireUser();
  if (!currentUser) return;
  if (!noteText.value.trim()) {
    uni.showToast({ title: "先写一点笔记", icon: "none" });
    return;
  }
  try {
    await readingApi.addNote({
      uid: currentUser.uid,
      bid: book.value.bid,
      chapterId: currentChapterId.value,
      paragraphIndex: activeParagraphIndex.value,
      selectedText: paragraphs.value[activeParagraphIndex.value] || "",
      note: noteText.value
    });
    noteText.value = "";
    await loadReaderState();
  } catch (error) {
    showError(error);
  }
}

async function addHighlight() {
  const currentUser = requireUser();
  if (!currentUser) return;
  try {
    await readingApi.addHighlight({
      uid: currentUser.uid,
      bid: book.value.bid,
      chapterId: currentChapterId.value,
      paragraphIndex: activeParagraphIndex.value,
      selectedText: paragraphs.value[activeParagraphIndex.value] || "",
      color: highlightColor.value
    });
    await loadReaderState();
  } catch (error) {
    showError(error);
  }
}

async function removeBookmark(bookmarkId) {
  await removeMark(() => readingApi.removeBookmark(bookmarkId, user.value.uid));
}

async function removeNote(noteId) {
  await removeMark(() => readingApi.removeNote(noteId, user.value.uid));
}

async function removeHighlight(highlightId) {
  await removeMark(() => readingApi.removeHighlight(highlightId, user.value.uid));
}

async function removeMark(action) {
  if (!user.value?.uid) return;
  try {
    await action();
    await loadReaderState();
  } catch (error) {
    showError(error);
  }
}

async function jumpToMark(item) {
  if (item.chapterId !== currentChapterId.value) {
    await openChapter(item.chapterId, false);
  }
  activeParagraphIndex.value = clampParagraph(item.paragraphIndex || 0);
  progressPercent.value = calcProgressPercent();
  focusedParagraphIndex.value = activeParagraphIndex.value;
  if (focusTimer) clearTimeout(focusTimer);
  focusTimer = setTimeout(() => {
    focusedParagraphIndex.value = -1;
  }, 1200);
  scheduleAutoSave();
}

function startEditNote(item) {
  editingNoteId.value = item.noteId;
  editingNoteText.value = item.note;
}

async function saveEditedNote(noteId) {
  const currentUser = requireUser();
  if (!currentUser) return;
  if (!editingNoteText.value.trim()) {
    uni.showToast({ title: "笔记不能为空", icon: "none" });
    return;
  }
  try {
    await readingApi.updateNote(noteId, { uid: currentUser.uid, note: editingNoteText.value });
    cancelEditNote();
    await loadReaderState();
  } catch (error) {
    showError(error);
  }
}

function cancelEditNote() {
  editingNoteId.value = "";
  editingNoteText.value = "";
}

function splitParagraphs(content) {
  return content.split(/\n+/).map((item) => item.trim()).filter(Boolean);
}

function clampParagraph(index) {
  const max = Math.max(paragraphs.value.length - 1, 0);
  return Math.min(Math.max(index, 0), max);
}

function calcProgressPercent() {
  if (!chapters.value.length) return 0;
  const chapterPart = Math.max(currentChapterIndex.value, 0) / chapters.value.length;
  const paragraphPart = paragraphs.value.length ? (activeParagraphIndex.value + 1) / paragraphs.value.length / chapters.value.length : 0;
  return Math.min(100, Math.max(1, Math.round((chapterPart + paragraphPart) * 100)));
}

function isHighlighted(index) {
  return highlights.value.some((item) => item.chapterId === currentChapterId.value && item.paragraphIndex === index);
}

function highlightColorClass(index) {
  const highlight = highlights.value.find((item) => item.chapterId === currentChapterId.value && item.paragraphIndex === index);
  return highlight ? `highlight-${highlight.color}` : "";
}

function setFontSize(value) {
  readerSettings.fontSize = value;
  saveReaderSettings();
}

function setTheme(value) {
  readerSettings.theme = value;
  saveReaderSettings();
}

function toggleNightMode() {
  readerSettings.theme = readerSettings.theme === "night" ? "paper" : "night";
  saveReaderSettings();
}

function loadReaderSettings() {
  try {
    const saved = uni.getStorageSync(READER_SETTINGS_KEY);
    if (saved?.fontSize && saved?.theme) {
      return { fontSize: saved.fontSize, theme: saved.theme };
    }
  } catch (error) {
    // Ignore storage errors and use defaults.
  }
  return { fontSize: "medium", theme: "paper" };
}

function saveReaderSettings() {
  try {
    uni.setStorageSync(READER_SETTINGS_KEY, { ...readerSettings });
  } catch (error) {
    showError(error);
  }
}

function goBack() {
  uni.navigateBack();
}
</script>

<style scoped>
.reader-page { color: #211713; transition: background 0.2s ease, color 0.2s ease; }
.theme-paper { background: #f8f3eb; }
.theme-warm { background: #fff1d8; }
.theme-green { background: #edf8ef; }
.theme-night { background: #171411; color: #f7ead7; }
.theme-night .panel { background: #241f1a; border-color: #3f3428; }
.theme-night .muted,
.theme-night .chapter-meta { color: #bda98f; }
.theme-night .paragraph { background: #1f1a15; color: #f7ead7; }
.theme-night .paragraph.active { background: #2b241d; border-color: #d6a05f; }
.theme-night .ghost-btn { background: #211b16; color: #f7ead7; border-color: #6b5741; }
.reader-top { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; gap: 12px; align-items: center; margin-bottom: 14px; }
.reader-book { font-size: 20px; font-weight: 800; }
.reader-title-box { min-width: 0; }
.reader-layout { display: grid; grid-template-columns: 230px minmax(0, 1fr) 300px; gap: 14px; align-items: start; }
.empty-panel { color: #6b7280; }
.chapter-sidebar, .mark-panel { position: sticky; top: 12px; display: grid; gap: 10px; max-height: calc(100vh - 32px); overflow: auto; }
.sidebar-title { font-size: 18px; font-weight: 800; }
.chapter-row { display: grid; grid-template-columns: 28px 1fr; gap: 8px; padding: 8px; border-radius: 8px; color: #4b5563; }
.chapter-row.active { background: #f6efe6; color: #8b4a1f; font-weight: 700; }
.content-panel { min-height: 70vh; max-width: 820px; margin: 0 auto; }
.reader-settings { display: grid; gap: 10px; padding: 12px; border: 1px solid #eadfcc; border-radius: 8px; background: rgba(255, 250, 243, 0.78); margin-bottom: 14px; }
.settings-title { font-size: 16px; font-weight: 800; }
.setting-group { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.setting-label { min-width: 40px; color: #8b735e; font-size: 13px; }
.chapter-nav { display: flex; justify-content: space-between; gap: 10px; align-items: center; margin-bottom: 18px; }
.progress-pill { padding: 6px 10px; border-radius: 999px; background: #ecfdf5; color: #047857; font-size: 13px; }
.progress-bar { height: 8px; border-radius: 999px; background: #eadfcc; overflow: hidden; margin: -6px 0 18px; }
.progress-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #9a5a27, #d6a05f); transition: width 0.2s ease; }
.chapter-title { font-size: 25px; font-weight: 900; line-height: 1.35; margin-bottom: 8px; }
.chapter-meta { color: #8b735e; font-size: 13px; margin-bottom: 18px; }
.paragraph-list { display: grid; gap: 12px; }
.paragraph { padding: 14px 16px; border-radius: 8px; line-height: 2.05; color: #2f241c; background: #fffaf3; border: 1px solid transparent; transition: box-shadow 0.2s ease, background 0.2s ease, border-color 0.2s ease; }
.paragraph.active { border-color: #9a5a27; background: #fff3dc; }
.paragraph.highlighted { box-shadow: inset 4px 0 0 #f4c76b; }
.paragraph.highlight-warm { box-shadow: inset 4px 0 0 #f4c76b; }
.paragraph.highlight-green { box-shadow: inset 4px 0 0 #84cc9a; }
.paragraph.highlight-blue { box-shadow: inset 4px 0 0 #93c5fd; }
.paragraph.jump-focus { animation: jumpFocus 1.2s ease; }
.ghost-btn { border: 1px solid #d1d5db; background: #ffffff; color: #374151; box-shadow: none; }
.current-pick { padding: 8px; border-radius: 8px; background: #f6efe6; color: #6b4423; font-size: 13px; }
.textarea { min-height: 86px; border: 1px solid #d1d5db; border-radius: 6px; padding: 10px; box-sizing: border-box; }
.color-row { display: flex; gap: 8px; flex-wrap: wrap; }
.selected { background: #2563eb; color: #ffffff !important; border-color: #2563eb; }
.mark-list { display: grid; gap: 10px; margin-top: 4px; }
.mark-title { font-weight: 800; margin-top: 8px; }
.mark-item { display: grid; gap: 5px; padding: 10px; border: 1px solid #eadfcc; border-radius: 8px; background: #ffffff; font-size: 13px; }
@keyframes jumpFocus {
  0% { box-shadow: 0 0 0 0 rgba(154, 90, 39, 0.45), inset 4px 0 0 #9a5a27; }
  70% { box-shadow: 0 0 0 10px rgba(154, 90, 39, 0), inset 4px 0 0 #9a5a27; }
  100% { box-shadow: inset 4px 0 0 #9a5a27; }
}
@media (max-width: 980px) {
  .reader-layout { grid-template-columns: 1fr; }
  .chapter-sidebar, .mark-panel { position: static; max-height: none; }
}
@media (max-width: 640px) {
  .reader-top { grid-template-columns: 1fr; }
  .chapter-nav { flex-direction: column; align-items: stretch; }
  .paragraph { font-size: 16px; }
}
</style>
