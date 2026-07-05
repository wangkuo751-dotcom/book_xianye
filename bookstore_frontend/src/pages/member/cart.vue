<template>
  <view class="page">
    <view class="space-between">
      <view class="title">购物车</view>
      <button size="mini" @click="goBooks">继续购书</button>
    </view>

    <view class="panel cart-panel">
      <view v-if="!cart.items?.length" class="muted">购物车还是空的。</view>
      <view v-for="item in cart.items" :key="item.cartItemId" class="cart-row">
        <view>
          <view class="book-name">{{ item.book.bname }}</view>
          <view class="muted">￥{{ item.book.currPrice }} × {{ item.quantity }}</view>
        </view>
        <view class="row">
          <input class="input quantity-input" type="number" v-model.number="item.quantity" />
          <button size="mini" @click="updateItem(item)">修改</button>
          <button size="mini" class="danger-btn" @click="removeItem(item)">删除</button>
        </view>
      </view>
      <view class="space-between total-row">
        <view>合计：￥{{ cart.total || 0 }}</view>
        <button class="primary-btn" :disabled="!cart.items?.length" @click="createOrder">生成订单</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { onMounted, reactive } from "vue";
import { cartApi, orderApi } from "../../common/api";
import { requireUser, showError } from "../../common/session";

const cart = reactive({ items: [], total: 0, totalQuantity: 0 });
let user = null;

onMounted(async () => {
  user = requireUser();
  if (user) await loadCart();
});

async function loadCart() {
  try {
    Object.assign(cart, await cartApi.list(user.uid));
  } catch (error) {
    showError(error);
  }
}

async function updateItem(item) {
  try {
    await cartApi.update(item.cartItemId, { uid: user.uid, quantity: Number(item.quantity) || 1 });
    await loadCart();
  } catch (error) {
    showError(error);
  }
}

async function removeItem(item) {
  try {
    await cartApi.remove(item.cartItemId, user.uid);
    await loadCart();
  } catch (error) {
    showError(error);
  }
}

async function createOrder() {
  try {
    const order = await orderApi.create({
      uid: user.uid,
      cartItemIds: cart.items.map((item) => item.cartItemId),
      address: "默认收货地址"
    });
    uni.navigateTo({ url: `/pages/member/order-detail?oid=${order.oid}` });
  } catch (error) {
    showError(error);
  }
}

function goBooks() {
  uni.navigateTo({ url: "/pages/member/books" });
}
</script>

<style scoped>
.cart-panel {
  display: grid;
  gap: 12px;
}

.cart-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #e5e7eb;
  padding-bottom: 10px;
}

.book-name {
  font-weight: 700;
}

.quantity-input {
  width: 80px;
}

.total-row {
  font-size: 18px;
  font-weight: 700;
}
</style>
