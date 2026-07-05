<template>
  <view class="auth-shell">
    <view class="line-art book-open"></view>
    <view class="line-art coffee-cup"></view>
    <view class="line-art wine-glass"></view>
    <view class="line-art book-stack"></view>

    <view class="brand-area">
      <image class="brand-logo" src="/static/xianye-logo.png" mode="aspectFit" />
      <view class="hero-title">开启你的闲页时光</view>
      <view class="hero-subtitle">AI 推荐 · 免费阅读 · 收藏阅读清单</view>
    </view>

    <view class="auth-card">
      <view class="mode-tabs">
        <button :class="{ active: mode === 'password' }" @click="mode = 'password'">密码登录</button>
        <button :class="{ active: mode === 'code' }" @click="mode = 'code'">邮箱验证码</button>
      </view>

      <template v-if="mode === 'password'">
        <view class="form-line">
          <input v-model="passwordForm.loginname" placeholder="邮箱或登录名" />
          <text class="arrow">›</text>
        </view>
        <view class="form-line">
          <input v-model="passwordForm.loginpass" password placeholder="登录密码" />
          <text class="arrow">›</text>
        </view>
        <button class="main-btn" :disabled="loggingIn" @click="loginByPassword">
          {{ loggingIn ? "登录中..." : "进入闲页" }}
        </button>
      </template>

      <template v-else>
        <view class="form-line">
          <input v-model="codeForm.email" placeholder="邮箱" />
          <button class="inline-code" :disabled="sendingCode" @click="sendCode">{{ sendingCode ? "发送中" : "验证码" }}</button>
        </view>
        <view class="form-line">
          <input v-model="codeForm.code" placeholder="6 位验证码" />
          <text class="arrow">›</text>
        </view>
        <view v-if="devCode" class="dev-code">测试验证码：{{ devCode }}</view>
        <button class="main-btn" :disabled="loggingIn" @click="loginByCode">
          {{ loggingIn ? "登录中..." : "验证码登录" }}
        </button>
      </template>

      <view class="auth-links">
        <button @click="goRegister">创建账号</button>
        <button @click="goBooks">先逛逛图书</button>
      </view>
      <view class="terms">登录即同意《空间使用须知》与《隐私政策》</view>
    </view>

    <view class="home-indicator"></view>
  </view>
</template>

<script setup>
import { reactive, ref } from "vue";
import { userApi } from "../../common/api";
import { saveUser, showError } from "../../common/session";

const mode = ref("password");
const passwordForm = reactive({ loginname: "", loginpass: "" });
const codeForm = reactive({ email: "", code: "" });
const devCode = ref("");
const sendingCode = ref(false);
const loggingIn = ref(false);

async function loginByPassword() {
  loggingIn.value = true;
  try {
    const user = await userApi.login(passwordForm);
    finishLogin(user);
  } catch (error) {
    showError(error);
  } finally {
    loggingIn.value = false;
  }
}

async function sendCode() {
  if (!codeForm.email.trim()) {
    uni.showToast({ title: "先输入邮箱", icon: "none" });
    return;
  }
  sendingCode.value = true;
  try {
    const result = await userApi.sendEmailCode({ email: codeForm.email, purpose: "login" });
    devCode.value = result.devCode || "";
    uni.showToast({ title: "验证码已发送", icon: "success" });
  } catch (error) {
    showError(error);
  } finally {
    sendingCode.value = false;
  }
}

async function loginByCode() {
  loggingIn.value = true;
  try {
    const user = await userApi.loginWithEmailCode(codeForm);
    finishLogin(user);
  } catch (error) {
    showError(error);
  } finally {
    loggingIn.value = false;
  }
}

function finishLogin(user) {
  saveUser(user);
  uni.navigateTo({ url: "/pages/member/books" });
}

function goRegister() {
  uni.navigateTo({ url: "/pages/member/register" });
}

function goBooks() {
  uni.navigateTo({ url: "/pages/member/books" });
}
</script>

<style scoped>
.auth-shell {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  padding: 32px 20px 42px;
  box-sizing: border-box;
  color: #211713;
  background:
    radial-gradient(circle at 50% 18%, rgba(255, 250, 235, 0.86), rgba(255, 250, 235, 0) 32%),
    linear-gradient(180deg, #fffdf4 0%, #fff9e9 58%, #f7ead7 100%);
}

.auth-shell::before {
  content: "";
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(154, 90, 39, 0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(154, 90, 39, 0.035) 1px, transparent 1px);
  background-size: 26px 26px;
  pointer-events: none;
}

.brand-area {
  position: relative;
  z-index: 2;
  margin: 58px auto 30px;
  text-align: center;
}

.brand-logo {
  width: 170px;
  height: 170px;
  margin-bottom: 42px;
}

.hero-title {
  font-size: 42px;
  line-height: 1.18;
  font-weight: 900;
  letter-spacing: 1px;
}

.hero-subtitle {
  margin-top: 14px;
  color: #3f2a23;
  font-size: 22px;
  font-weight: 600;
}

.auth-card {
  position: relative;
  z-index: 2;
  width: min(760px, calc(100vw - 44px));
  margin: 0 auto;
  padding: 34px 58px 38px;
  box-sizing: border-box;
  border-radius: 34px;
  background: rgba(255, 253, 241, 0.86);
  box-shadow: 0 20px 48px rgba(104, 65, 35, 0.18);
  backdrop-filter: blur(10px);
}

.mode-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 10px;
}

.mode-tabs button,
.auth-links button,
.inline-code {
  border: 1px solid #d1d5db;
  background: #ffffff;
  color: #374151;
  font-size: 16px;
  box-shadow: none;
}

.mode-tabs button {
  height: 42px;
  border-radius: 6px;
}

.mode-tabs .active {
  background: #2563eb;
  color: #ffffff;
  font-weight: 700;
  border-color: #2563eb;
  box-shadow: none;
}

.form-line {
  min-height: 76px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid rgba(123, 103, 88, 0.36);
}

.form-line input {
  height: 56px;
  border: 0;
  background: transparent;
  font-size: 24px;
  color: #2b1b16;
}

.form-line input::placeholder {
  color: #76665b;
}

.arrow {
  color: #8c7b6e;
  font-size: 44px;
  line-height: 1;
}

.inline-code {
  min-width: 94px;
  font-size: 18px;
  color: #374151;
}

.dev-code {
  margin-top: 12px;
  padding: 9px 12px;
  border-radius: 14px;
  background: #fff3de;
  color: #9a5a27;
  font-size: 15px;
}

.main-btn {
  width: 100%;
  height: 48px;
  margin-top: 38px;
  border: 1px solid #2563eb;
  border-radius: 6px;
  background: #2563eb;
  color: #ffffff;
  font-size: 18px;
  font-weight: 700;
  box-shadow: none;
}

.auth-links {
  margin-top: 22px;
  display: flex;
  justify-content: center;
  gap: 28px;
}

.terms {
  margin-top: 22px;
  text-align: center;
  color: #5f4b40;
  font-size: 17px;
}

.home-indicator {
  position: relative;
  z-index: 2;
  width: 280px;
  height: 8px;
  margin: 54px auto 0;
  border-radius: 999px;
  background: #111;
}

.line-art {
  position: absolute;
  z-index: 1;
  opacity: 0.74;
  pointer-events: none;
}

.book-open {
  left: -86px;
  top: 230px;
  width: 310px;
  height: 150px;
  border: 3px solid #a97955;
  border-top: 0;
  border-radius: 0 0 55px 55px;
  transform: rotate(-12deg);
}

.book-open::before,
.book-open::after {
  content: "";
  position: absolute;
  top: -56px;
  width: 160px;
  height: 132px;
  border: 3px solid #a97955;
  border-bottom: 0;
  background: transparent;
}

.book-open::before {
  left: 8px;
  transform: skewY(18deg);
  border-radius: 35px 8px 0 0;
}

.book-open::after {
  right: 8px;
  transform: skewY(-18deg);
  border-radius: 8px 35px 0 0;
}

.coffee-cup {
  right: 54px;
  top: 154px;
  width: 126px;
  height: 78px;
  border: 3px solid #a97955;
  border-radius: 10px 10px 48px 48px;
}

.coffee-cup::before {
  content: "";
  position: absolute;
  right: -44px;
  top: 16px;
  width: 46px;
  height: 42px;
  border: 3px solid #a97955;
  border-left: 0;
  border-radius: 0 44px 44px 0;
}

.coffee-cup::after {
  content: "";
  position: absolute;
  left: -26px;
  right: -40px;
  bottom: -28px;
  height: 20px;
  border: 3px solid #a97955;
  border-radius: 50%;
}

.wine-glass {
  right: 76px;
  top: 420px;
  width: 72px;
  height: 110px;
  border-top: 3px solid #a97955;
}

.wine-glass::before {
  content: "";
  position: absolute;
  left: 4px;
  top: 0;
  width: 64px;
  height: 58px;
  border: 3px solid #a97955;
  border-top: 0;
  border-radius: 0 0 40px 40px;
}

.wine-glass::after {
  content: "";
  position: absolute;
  left: 34px;
  top: 60px;
  width: 3px;
  height: 54px;
  background: #a97955;
  box-shadow: -30px 54px 0 -1px #a97955, 30px 54px 0 -1px #a97955;
}

.book-stack {
  left: -52px;
  bottom: 70px;
  width: 250px;
  height: 110px;
  border: 3px solid #a97955;
  border-radius: 8px 28px 28px 8px;
  transform: rotate(19deg);
}

.book-stack::before {
  content: "";
  position: absolute;
  left: 18px;
  right: 18px;
  top: -34px;
  height: 52px;
  border: 3px solid #a97955;
  background: #fff9e9;
  transform: rotate(-16deg);
}

@media (max-width: 760px) {
  .auth-shell { padding: 26px 16px 34px; }
  .brand-area { margin-top: 36px; }
  .brand-logo { width: 132px; height: 132px; margin-bottom: 30px; }
  .hero-title { font-size: 34px; }
  .hero-subtitle { font-size: 18px; }
  .auth-card { width: min(100%, 520px); padding: 26px 30px 30px; border-radius: 28px; }
  .form-line input { font-size: 20px; }
  .main-btn { height: 48px; font-size: 18px; }
  .coffee-cup { right: -20px; top: 150px; transform: scale(0.72); }
  .book-open { left: -150px; top: 250px; transform: scale(0.72) rotate(-12deg); }
  .wine-glass { right: -10px; top: 430px; transform: scale(0.72); }
  .book-stack { left: -120px; bottom: 58px; transform: scale(0.72) rotate(19deg); }
}
</style>
