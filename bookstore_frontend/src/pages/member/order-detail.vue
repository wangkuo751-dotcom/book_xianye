<template>
  <view class="page">
    <view v-if="order" class="panel order-detail">
      <view class="space-between">
        <view>
          <view class="title">订单详情</view>
          <view class="muted">订单号：{{ order.oid }}</view>
        </view>
        <view class="status">{{ statusText(order.status) }}</view>
      </view>

      <view class="meta-grid">
        <view class="muted">下单时间：{{ order.ordertime }}</view>
        <view class="muted">收货地址：{{ order.address }}</view>
      </view>

      <view class="items">
        <view v-for="item in order.items" :key="item.orderItemId" class="item-row">
          <view class="item-name">{{ item.bname }}</view>
          <view class="item-price">￥{{ item.currPrice }} × {{ item.quantity }}</view>
        </view>
      </view>

      <view class="space-between total-row">
        <view>合计：￥{{ order.total }}</view>
        <view class="row">
          <button v-if="order.status === 1" class="primary-btn" @click="payWithAlipay">支付宝沙箱支付</button>
          <button v-if="order.status === 1" class="text-btn" @click="markPaid">模拟已支付</button>
          <button v-if="[1, 2].includes(order.status)" class="danger-btn" @click="cancel">取消</button>
          <button v-if="order.status === 3" class="primary-btn" @click="confirm">确认收货</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from "vue";
import { onLoad } from "@dcloudio/uni-app";
import { orderApi } from "../../common/api";
import { requireUser, showError } from "../../common/session";

const order = ref(null);
let user = null;
let orderId = "";

onLoad(async (options) => {
  user = requireUser();
  if (!user) return;
  orderId = options.oid;
  await loadOrder();
});

async function loadOrder() {
  try {
    order.value = await orderApi.detail(orderId, user.uid);
  } catch (error) {
    showError(error);
  }
}

async function payWithAlipay() {
  try {
    const payment = await orderApi.alipayPay(orderId, user.uid);
    openPayUrl(payment.payUrl);
    uni.showToast({ title: "已打开沙箱支付", icon: "none" });
  } catch (error) {
    showError(error);
  }
}

async function markPaid() {
  await runAction(() => orderApi.pay(orderId, user.uid));
}

async function cancel() {
  await runAction(() => orderApi.cancel(orderId, user.uid));
}

async function confirm() {
  await runAction(() => orderApi.confirm(orderId, user.uid));
}

async function runAction(action) {
  try {
    order.value = await action();
  } catch (error) {
    showError(error);
  }
}

function openPayUrl(payUrl) {
  if (typeof window !== "undefined" && payUrl) {
    window.open(payUrl, "_blank");
    return;
  }
  uni.setClipboardData({ data: payUrl });
}

function statusText(status) {
  return ["", "未付款", "未发货", "未收货", "交易成功", "已取消", "已退款"][status] || "未知";
}
</script>

<style scoped>
.order-detail {
  display: grid;
  gap: 16px;
}

.status {
  color: #9a4f2d;
  font-weight: 700;
}

.meta-grid {
  display: grid;
  gap: 6px;
  font-size: 14px;
}

.items {
  border-top: 1px solid rgba(154, 79, 45, 0.14);
}

.item-row {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  border-bottom: 1px solid rgba(154, 79, 45, 0.14);
  padding: 12px 0;
  font-size: 15px;
}

.item-name {
  flex: 1;
  font-weight: 600;
}

.item-price {
  color: #8a6c56;
  white-space: nowrap;
}

.total-row {
  align-items: center;
  font-weight: 700;
}
</style>
