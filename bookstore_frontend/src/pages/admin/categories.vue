<template>
  <view class="page">
    <admin-nav active="categories" />
    <view class="panel form-panel">
      <view class="title">分类管理</view>
      <view class="row">
        <input class="input" v-model="form.cname" placeholder="分类名称" />
        <input class="input" v-model="form.desc" placeholder="分类描述" />
        <input class="input small-input" type="number" v-model.number="form.orderBy" placeholder="序号" />
      </view>
      <view class="row">
        <picker :range="parentOptions" range-key="label" @change="chooseParent">
          <button>{{ selectedParentLabel }}</button>
        </picker>
        <button class="primary-btn" @click="saveCategory">{{ editingId ? "保存修改" : "添加分类" }}</button>
        <button v-if="editingId" @click="resetForm">取消编辑</button>
      </view>
    </view>

    <view class="list">
      <view v-for="category in categories" :key="category.cid" class="panel row-card">
        <view>
          <view class="name">{{ category.cname }}</view>
          <view class="muted">父分类：{{ category.pid || "一级分类" }} · 序号：{{ category.orderBy }}</view>
          <view class="muted">{{ category.desc }}</view>
        </view>
        <view class="row">
          <button size="mini" @click="editCategory(category)">编辑</button>
          <button size="mini" class="danger-btn" @click="deleteCategory(category.cid)">删除</button>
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
const editingId = ref("");
const form = reactive({ cname: "", desc: "", orderBy: 0, pid: "" });

const parentOptions = computed(() => [{ label: "一级分类", cid: "" }, ...categories.value.map((item) => ({ label: item.cname, cid: item.cid }))]);
const selectedParentLabel = computed(() => parentOptions.value.find((item) => item.cid === form.pid)?.label || "一级分类");

onMounted(async () => {
  admin.value = requireAdmin();
  if (admin.value) await loadCategories();
});

async function loadCategories() {
  categories.value = await adminApi.categories();
}

function chooseParent(event) {
  form.pid = parentOptions.value[event.detail.value].cid;
}

async function saveCategory() {
  try {
    if (editingId.value) {
      await adminApi.updateCategory(editingId.value, { adminId: admin.value.adminId, cname: form.cname, desc: form.desc, orderBy: form.orderBy });
    } else if (form.pid) {
      await adminApi.addChildCategory({ adminId: admin.value.adminId, pid: form.pid, cname: form.cname, desc: form.desc, orderBy: form.orderBy });
    } else {
      await adminApi.addRootCategory({ adminId: admin.value.adminId, cname: form.cname, desc: form.desc, orderBy: form.orderBy });
    }
    resetForm();
    await loadCategories();
  } catch (error) {
    showError(error);
  }
}

function editCategory(category) {
  editingId.value = category.cid;
  Object.assign(form, { cname: category.cname, desc: category.desc, orderBy: category.orderBy, pid: category.pid || "" });
}

async function deleteCategory(categoryId) {
  try {
    await adminApi.deleteCategory(categoryId, admin.value.adminId);
    await loadCategories();
  } catch (error) {
    showError(error);
  }
}

function resetForm() {
  editingId.value = "";
  Object.assign(form, { cname: "", desc: "", orderBy: 0, pid: "" });
}
</script>

<style scoped>
.form-panel {
  display: grid;
  gap: 12px;
  margin-bottom: 14px;
}

.small-input {
  width: 90px;
}

.list {
  display: grid;
  gap: 10px;
}

.row-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.name {
  font-weight: 700;
}
</style>
