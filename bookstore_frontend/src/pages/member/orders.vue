<template>
  <view class="page">
    <view class="space-between">
      <view class="title">我的订单</view>
      <button size="mini" @click="goBooks">继续购书</button>
    </view>

    <view class="order-list">
      <view v-for="order in orders" :key="order.oid" class="panel order-card" @click="goDetail(order.oid)">
        <view class="space-between">
          <view>订单号：{{ order.oid }}</view>
          <view class="status">{{ statusText(order.status) }}</view>
        </view>
        <view class="muted">时间：{{ order.ordertime }}</view>
        <view>合计：￥{{ order.total }}</view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { orderApi } from "../../common/api";
import { requireUser, showError } from "../../common/session";

const orders = ref([]);
let user = null;

onMounted(async () => {
  user = requireUser();
  if (!user) return;
  try {
    const result = await orderApi.list({ uid: user.uid });
    orders.value = result.items;
  } catch (error) {
    showError(error);
  }
});

function goDetail(orderId) {
  uni.navigateTo({ url: `/pages/member/order-detail?oid=${orderId}` });
}

function goBooks() {
  uni.navigateTo({ url: "/pages/member/books" });
}

function statusText(status) {
  return ["", "未付款", "未发货", "未收货", "交易成功", "已取消", "已退款"][status] || "未知";
}
</script>

<style scoped>
.order-list {
  display: grid;
  gap: 12px;
}

.status {
  color: #2563eb;
  font-weight: 700;
}
</style>
