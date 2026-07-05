<template>
  <view class="panel nav">
    <view class="brand">后台管理</view>
    <view class="row">
      <button size="mini" :class="{ active: active === 'categories' }" @click="go('/pages/admin/categories')">分类管理</button>
      <button size="mini" :class="{ active: active === 'books' }" @click="go('/pages/admin/books')">图书管理</button>
      <button size="mini" :class="{ active: active === 'chapters' }" @click="go('/pages/admin/chapters')">章节管理</button>
      <button size="mini" :class="{ active: active === 'orders' }" @click="go('/pages/admin/orders')">订单管理</button>
      <button size="mini" @click="logout">退出</button>
    </view>
  </view>
</template>

<script setup>
import { adminApi } from "../../../common/api";
import { clearAdmin, getAdmin, showError } from "../../../common/session";

defineProps({
  active: {
    type: String,
    default: ""
  }
});

function go(url) {
  uni.navigateTo({ url });
}

async function logout() {
  const admin = getAdmin();
  try {
    if (admin?.adminId) {
      await adminApi.logout(admin.adminId);
    }
    clearAdmin();
    uni.navigateTo({ url: "/pages/admin/login" });
  } catch (error) {
    showError(error);
  }
}
</script>

<style scoped>
.nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.brand {
  font-size: 18px;
  font-weight: 700;
}

.active {
  background: #2563eb;
  color: #ffffff !important;
  border-color: #2563eb;
  box-shadow: none;
}
</style>
