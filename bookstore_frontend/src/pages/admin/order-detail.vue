<template>
  <view class="page">
    <admin-nav active="orders" />
    <view v-if="order" class="panel">
      <view class="space-between">
        <view class="title">订单详情</view>
        <view class="status">{{ statusText(order.status) }}</view>
      </view>
      <view class="muted">订单号：{{ order.oid }}</view>
      <view class="muted">用户：{{ order.uid }}</view>
      <view class="muted">地址：{{ order.address }}</view>
      <view class="items">
        <view v-for="item in order.items" :key="item.orderItemId" class="item-row">
          <view>{{ item.bname }}</view>
          <view>￥{{ item.currPrice }} × {{ item.quantity }}</view>
        </view>
      </view>
      <view class="space-between">
        <view class="total">合计：￥{{ order.total }}</view>
        <view class="row">
          <button v-if="order.status === 2" class="primary-btn" @click="ship">发货</button>
          <button v-if="order.status === 2" class="text-btn" @click="refund">退款</button>
          <button v-if="[1, 2].includes(order.status)" class="danger-btn" @click="cancel">取消</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from "vue";
import { onLoad } from "@dcloudio/uni-app";
import AdminNav from "./components/AdminNav.vue";
import { adminApi } from "../../common/api";
import { requireAdmin, showError } from "../../common/session";

const admin = ref(null);
const order = ref(null);
let orderId = "";

onLoad(async (options) => {
  admin.value = requireAdmin();
  if (!admin.value) return;
  orderId = options.oid;
  await loadOrder();
});

async function loadOrder() {
  try {
    order.value = await adminApi.orderDetail(orderId);
  } catch (error) {
    showError(error);
  }
}

async function ship() {
  await runAction(() => adminApi.shipOrder(orderId, admin.value.adminId));
}

async function cancel() {
  await runAction(() => adminApi.cancelOrder(orderId, admin.value.adminId));
}

async function refund() {
  await runAction(() =>
    adminApi.refundOrder(orderId, {
      adminId: admin.value.adminId,
      reason: "管理员发起支付宝沙箱退款"
    })
  );
}

async function runAction(action) {
  try {
    order.value = await action();
  } catch (error) {
    showError(error);
  }
}

function statusText(status) {
  return ["", "未付款", "未发货", "未收货", "交易成功", "已取消", "已退款"][status] || "未知";
}
</script>

<style scoped>
.status {
  color: #2563eb;
  font-weight: 700;
}

.items {
  margin: 18px 0;
  border-top: 1px solid #e5e7eb;
}

.item-row {
  display: flex;
  justify-content: space-between;
  border-bottom: 1px solid #e5e7eb;
  padding: 12px 0;
}

.total {
  font-weight: 700;
}
</style>
