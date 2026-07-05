<template>
  <view class="page">
    <admin-nav active="orders" />
    <view class="panel filter-panel">
      <view class="title">订单管理</view>
      <picker :range="statusOptions" range-key="label" @change="chooseStatus">
        <button>{{ selectedStatusLabel }}</button>
      </picker>
      <button class="primary-btn" @click="loadOrders">刷新</button>
    </view>

    <view class="list">
      <view v-for="order in orders" :key="order.oid" class="panel order-card">
        <view @click="goDetail(order.oid)">
          <view class="space-between">
            <view class="name">订单：{{ order.oid }}</view>
            <view class="status">{{ statusText(order.status) }}</view>
          </view>
          <view class="muted">用户：{{ order.uid }} · ￥{{ order.total }}</view>
        </view>
        <view class="row">
          <button v-if="order.status === 2" size="mini" class="primary-btn" @click="ship(order.oid)">发货</button>
          <button v-if="order.status === 2" size="mini" class="text-btn" @click="refund(order.oid)">退款</button>
          <button v-if="[1, 2].includes(order.status)" size="mini" class="danger-btn" @click="cancel(order.oid)">取消</button>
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
const orders = ref([]);
const filters = reactive({ status: "", page: 1, size: 20 });
const statusOptions = [
  { label: "全部状态", value: "" },
  { label: "未付款", value: 1 },
  { label: "未发货", value: 2 },
  { label: "未收货", value: 3 },
  { label: "交易成功", value: 4 },
  { label: "已取消", value: 5 },
  { label: "已退款", value: 6 }
];
const selectedStatusLabel = computed(() => statusOptions.find((item) => item.value === filters.status)?.label || "全部状态");

onMounted(async () => {
  admin.value = requireAdmin();
  if (admin.value) await loadOrders();
});

async function loadOrders() {
  try {
    const result = await adminApi.orders(filters);
    orders.value = result.items;
  } catch (error) {
    showError(error);
  }
}

function chooseStatus(event) {
  filters.status = statusOptions[event.detail.value].value;
  loadOrders();
}

async function ship(orderId) {
  await runAction(() => adminApi.shipOrder(orderId, admin.value.adminId));
}

async function cancel(orderId) {
  await runAction(() => adminApi.cancelOrder(orderId, admin.value.adminId));
}

async function refund(orderId) {
  await runAction(() =>
    adminApi.refundOrder(orderId, {
      adminId: admin.value.adminId,
      reason: "管理员发起支付宝沙箱退款"
    })
  );
}

async function runAction(action) {
  try {
    await action();
    await loadOrders();
  } catch (error) {
    showError(error);
  }
}

function goDetail(orderId) {
  uni.navigateTo({ url: `/pages/admin/order-detail?oid=${orderId}` });
}

function statusText(status) {
  return ["", "未付款", "未发货", "未收货", "交易成功", "已取消", "已退款"][status] || "未知";
}
</script>

<style scoped>
.filter-panel {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}

.list {
  display: grid;
  gap: 10px;
}

.order-card {
  display: grid;
  gap: 10px;
}

.name {
  font-weight: 700;
}

.status {
  color: #2563eb;
  font-weight: 700;
}
</style>
