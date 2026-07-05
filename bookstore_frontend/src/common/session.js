const USER_KEY = "bookstore_user";
const ADMIN_KEY = "bookstore_admin";

export function saveUser(user) {
  uni.setStorageSync(USER_KEY, user);
}

export function getUser() {
  return uni.getStorageSync(USER_KEY) || null;
}

export function clearUser() {
  uni.removeStorageSync(USER_KEY);
}

export function requireUser() {
  const user = getUser();
  if (!user?.uid) {
    uni.navigateTo({ url: "/pages/member/login" });
    return null;
  }
  return user;
}

export function saveAdmin(admin) {
  uni.setStorageSync(ADMIN_KEY, admin);
}

export function getAdmin() {
  return uni.getStorageSync(ADMIN_KEY) || null;
}

export function clearAdmin() {
  uni.removeStorageSync(ADMIN_KEY);
}

export function requireAdmin() {
  const admin = getAdmin();
  if (!admin?.adminId) {
    uni.navigateTo({ url: "/pages/admin/login" });
    return null;
  }
  return admin;
}

export function showError(error) {
  uni.showToast({
    title: error?.message || "操作失败",
    icon: "none"
  });
}
