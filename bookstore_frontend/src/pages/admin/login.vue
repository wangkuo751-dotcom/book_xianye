<template>
  <view class="page auth-page">
    <view class="panel form-panel">
      <view class="title">管理员登录</view>
      <input class="input" v-model="form.adminname" placeholder="管理员账号" />
      <input class="input" v-model="form.adminpwd" password placeholder="管理员密码" />
      <button class="primary-btn" @click="login">登录后台</button>
      <button @click="goFront">返回前台</button>
    </view>
  </view>
</template>

<script setup>
import { reactive } from "vue";
import { adminApi } from "../../common/api";
import { saveAdmin, showError } from "../../common/session";

const form = reactive({ adminname: "admin", adminpwd: "admin123" });

async function login() {
  try {
    const admin = await adminApi.login(form);
    saveAdmin(admin);
    uni.navigateTo({ url: "/pages/admin/categories" });
  } catch (error) {
    showError(error);
  }
}

function goFront() {
  uni.navigateTo({ url: "/pages/member/books" });
}
</script>

<style scoped>
.auth-page {
  display: flex;
  justify-content: center;
}

.form-panel {
  width: 100%;
  max-width: 420px;
  display: grid;
  gap: 12px;
}
</style>
