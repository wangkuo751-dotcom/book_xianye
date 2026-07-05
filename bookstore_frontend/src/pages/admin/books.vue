<template>
  <view class="page">
    <admin-nav active="books" />
    <view class="panel form-panel">
      <view class="title">图书管理</view>
      <view class="grid-form">
        <view class="form-field">
          <text class="field-label">图书名称</text>
          <input class="input" v-model="form.bname" placeholder="请输入图书名称" />
        </view>
        <view class="form-field">
          <text class="field-label">作者</text>
          <input class="input" v-model="form.author" placeholder="请输入作者" />
        </view>
        <view class="form-field">
          <text class="field-label">当前价</text>
          <input class="input" v-model.number="form.currPrice" type="number" placeholder="当前售价" />
        </view>
        <view class="form-field">
          <text class="field-label">定价</text>
          <input class="input" v-model.number="form.price" type="number" placeholder="图书定价" />
        </view>
        <view class="form-field">
          <text class="field-label">出版社</text>
          <input class="input" v-model="form.press" placeholder="请输入出版社" />
        </view>
        <view class="form-field">
          <text class="field-label">分类</text>
          <picker :range="categories" range-key="cname" @change="chooseCategory">
            <button class="select-btn">{{ selectedCategoryName || "未选择分类" }}</button>
          </picker>
        </view>
        <view class="form-field cover-field">
          <text class="field-label">当前封面预览</text>
          <view class="cover-preview">
            <image v-if="coverOf(form)" class="cover-preview-image" :src="coverOf(form)" mode="aspectFill" />
            <text v-else>无封面</text>
          </view>
        </view>
        <view class="form-field">
          <text class="field-label">大封面路径</text>
          <input class="input" v-model="form.image_w" placeholder="如 /static/covers/book.jpg" />
        </view>
        <view class="form-field">
          <text class="field-label">小封面路径</text>
          <input class="input" v-model="form.image_b" placeholder="如 /static/covers/book.jpg" />
        </view>
      </view>
      <view class="row form-actions">
        <button class="primary-btn" @click="saveBook">{{ editingId ? "保存图书" : "添加图书" }}</button>
        <button v-if="editingId" @click="resetForm">取消编辑</button>
      </view>
    </view>

    <view class="panel filter-panel">
      <input class="input" v-model="filters.name" placeholder="按书名筛选" />
      <input class="input" v-model="filters.author" placeholder="按作者筛选" />
      <button class="primary-btn" @click="loadBooks">搜索</button>
    </view>

    <view class="list">
      <view v-for="book in books" :key="book.bid" class="panel row-card">
        <view class="admin-cover">
          <image v-if="coverOf(book)" class="admin-cover-image" :src="coverOf(book)" mode="aspectFill" />
          <text v-else>{{ book.bname.slice(0, 2) }}</text>
        </view>
        <view class="book-main">
          <view class="name">{{ book.bname }}</view>
          <view class="muted">{{ book.author }} · {{ book.press }}</view>
          <view class="book-price">￥{{ book.currPrice }}</view>
        </view>
        <view class="row book-actions">
          <button size="mini" @click="manageChapters(book.bid)">章节</button>
          <button size="mini" @click="editBook(book)">编辑</button>
          <button size="mini" class="danger-btn" @click="deleteBook(book.bid)">删除</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import AdminNav from "./components/AdminNav.vue";
import { adminApi } from "../../common/api";
import { requireAdmin, showError } from "../../common/session";

const admin = ref(null);
const categories = ref([]);
const books = ref([]);
const editingId = ref("");
const filters = reactive({ name: "", author: "", page: 1, size: 20 });
const form = reactive(defaultBook());

const selectedCategoryName = computed(() => categories.value.find((item) => item.cid === form.cid)?.cname || "");

onMounted(async () => {
  admin.value = requireAdmin();
  if (!admin.value) return;
  categories.value = await adminApi.categories();
  await loadBooks();
});

async function loadBooks() {
  try {
    const result = await adminApi.books(filters);
    books.value = result.items;
  } catch (error) {
    showError(error);
  }
}

function chooseCategory(event) {
  form.cid = categories.value[event.detail.value].cid;
}

async function saveBook() {
  try {
    const payload = { adminId: admin.value.adminId, ...form };
    if (editingId.value) {
      await adminApi.updateBook(editingId.value, payload);
    } else {
      await adminApi.addBook(payload);
    }
    resetForm();
    await loadBooks();
  } catch (error) {
    showError(error);
  }
}

function editBook(book) {
  editingId.value = book.bid;
  Object.assign(form, book);
}

function manageChapters(bookId) {
  uni.navigateTo({ url: `/pages/admin/chapters?bookId=${bookId}` });
}

async function deleteBook(bookId) {
  try {
    await adminApi.deleteBook(bookId, admin.value.adminId);
    await loadBooks();
  } catch (error) {
    showError(error);
  }
}

function resetForm() {
  editingId.value = "";
  Object.assign(form, defaultBook());
}

function coverOf(book) {
  return book?.image_b || book?.image_w || "";
}

function defaultBook() {
  return {
    bname: "",
    author: "",
    price: 0,
    currPrice: 0,
    discount: 10,
    press: "",
    edition: 1,
    pageNum: 1,
    wordNum: 0,
    printtime: "2026-07-03",
    booksize: 16,
    paper: "offset paper",
    cid: "",
    image_w: "/static/xianye-logo.png",
    image_b: "/static/xianye-logo.png",
    orderBy: 0
  };
}
</script>

<style scoped>
.form-panel,
.filter-panel {
  display: grid;
  gap: 14px;
  margin-bottom: 16px;
}

.grid-form {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 12px;
}

.form-field {
  display: grid;
  gap: 6px;
}

.field-label {
  color: #7c6857;
  font-size: 13px;
  font-weight: 700;
}

.select-btn {
  width: 100%;
  margin: 0;
}

.cover-field {
  align-self: start;
}

.cover-preview {
  width: 64px;
  height: 86px;
  border: 1px solid #ead8bd;
  border-radius: 8px;
  background: #f3e8d8;
  color: #8b4a1f;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  overflow: hidden;
}

.cover-preview-image {
  width: 100%;
  height: 100%;
  display: block;
}

.filter-panel {
  grid-template-columns: 1fr 1fr auto;
  align-items: center;
}

.list {
  display: grid;
  gap: 12px;
}

.row-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 14px 16px;
}

.name {
  font-size: 17px;
  font-weight: 800;
  line-height: 1.35;
}

.book-main {
  min-width: 0;
  flex: 1;
  display: grid;
  gap: 3px;
}

.book-price {
  color: #9a5a27;
  font-size: 15px;
  font-weight: 800;
}

.book-actions,
.form-actions {
  flex-wrap: wrap;
  justify-content: flex-end;
}

.admin-cover {
  width: 58px;
  height: 80px;
  border-radius: 8px;
  background: #f3e8d8;
  color: #8b4a1f;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  overflow: hidden;
  flex: 0 0 auto;
}

.admin-cover-image {
  width: 100%;
  height: 100%;
  display: block;
}

@media (max-width: 760px) {
  .filter-panel {
    grid-template-columns: 1fr;
  }

  .row-card {
    display: grid;
    grid-template-columns: 58px 1fr;
  }

  .book-actions {
    grid-column: 1 / -1;
    justify-content: flex-start;
  }
}
</style>
