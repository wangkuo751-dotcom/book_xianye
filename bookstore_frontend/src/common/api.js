const BASE_URL = "http://127.0.0.1:8000";
const USER_KEY = "bookstore_user";

function request(path, options = {}) {
  const token = getAccessToken();
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.header || {})
  };
  return new Promise((resolve, reject) => {
    uni.request({
      url: `${BASE_URL}${path}`,
      method: options.method || "GET",
      data: options.data || {},
      header: headers,
      success(response) {
        if (response.statusCode >= 200 && response.statusCode < 300) {
          resolve(response.data);
          return;
        }
        reject({
          statusCode: response.statusCode,
          message: response.data?.detail || "请求失败"
        });
      },
      fail(error) {
        reject({ statusCode: 0, message: error.errMsg || "网络请求失败" });
      }
    });
  });
}

function getAccessToken() {
  try {
    return uni.getStorageSync(USER_KEY)?.accessToken || "";
  } catch (error) {
    return "";
  }
}

function query(params = {}) {
  const items = Object.entries(params).filter(([, value]) => value !== "" && value !== undefined && value !== null);
  if (!items.length) return "";
  return `?${items.map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(value)}`).join("&")}`;
}

export const userApi = {
  register(data) {
    return request("/users/register", { method: "POST", data });
  },
  activate(data) {
    return request("/users/activate", { method: "POST", data });
  },
  login(data) {
    return request("/users/login", { method: "POST", data });
  },
  sendEmailCode(data) {
    return request("/users/email-code/send", { method: "POST", data });
  },
  registerWithEmailCode(data) {
    return request("/users/register-with-email-code", { method: "POST", data });
  },
  loginWithEmailCode(data) {
    return request("/users/login/email-code", { method: "POST", data });
  },
  logout(uid) {
    return request("/users/logout", { method: "POST", data: { uid } });
  }
};

export const catalogApi = {
  categories() {
    return request("/categories");
  },
  books(params = {}) {
    return request(`/books${query(params)}`);
  },
  bookDetail(bookId) {
    return request(`/books/${bookId}`);
  },
  preview(bookId) {
    return request(`/books/${bookId}/preview`);
  },
  chapters(bookId) {
    return request(`/books/${bookId}/chapters`);
  },
  chapter(bookId, chapterId) {
    return request(`/books/${bookId}/chapters/${chapterId}`);
  }
};

export const aiApi = {
  recommendBooks(data) {
    return request("/ai/book-recommendations", { method: "POST", data });
  },
  personalizedRecommendations(data) {
    return request("/ai/personalized-recommendations", { method: "POST", data });
  }
};

export const readingApi = {
  preferences(uid) {
    return request(`/reading/preferences${query({ uid })}`);
  },
  savePreferences(data) {
    return request("/reading/preferences", { method: "PUT", data });
  },
  favorites(uid) {
    return request(`/reading/favorites${query({ uid })}`);
  },
  addFavorite(data) {
    return request("/reading/favorites", { method: "POST", data });
  },
  removeFavorite(bid, uid) {
    return request(`/reading/favorites/${bid}${query({ uid })}`, { method: "DELETE" });
  },
  history(uid) {
    return request(`/reading/history${query({ uid })}`);
  },
  addHistory(data) {
    return request("/reading/history", { method: "POST", data });
  },
  progress(uid) {
    return request(`/reading/progress${query({ uid })}`);
  },
  saveProgress(data) {
    return request("/reading/progress", { method: "PUT", data });
  },
  bookmarks(uid, bid = "") {
    return request(`/reading/bookmarks${query({ uid, bid })}`);
  },
  addBookmark(data) {
    return request("/reading/bookmarks", { method: "POST", data });
  },
  removeBookmark(bookmarkId, uid) {
    return request(`/reading/bookmarks/${bookmarkId}${query({ uid })}`, { method: "DELETE" });
  },
  notes(uid, bid = "") {
    return request(`/reading/notes${query({ uid, bid })}`);
  },
  addNote(data) {
    return request("/reading/notes", { method: "POST", data });
  },
  updateNote(noteId, data) {
    return request(`/reading/notes/${noteId}`, { method: "PATCH", data });
  },
  removeNote(noteId, uid) {
    return request(`/reading/notes/${noteId}${query({ uid })}`, { method: "DELETE" });
  },
  highlights(uid, bid = "") {
    return request(`/reading/highlights${query({ uid, bid })}`);
  },
  addHighlight(data) {
    return request("/reading/highlights", { method: "POST", data });
  },
  removeHighlight(highlightId, uid) {
    return request(`/reading/highlights/${highlightId}${query({ uid })}`, { method: "DELETE" });
  }
};

export const cartApi = {
  add(data) {
    return request("/cart/items", { method: "POST", data });
  },
  list(uid) {
    return request(`/cart${query({ uid })}`);
  },
  update(cartItemId, data) {
    return request(`/cart/items/${cartItemId}`, { method: "PATCH", data });
  },
  remove(cartItemId, uid) {
    return request(`/cart/items/${cartItemId}${query({ uid })}`, { method: "DELETE" });
  },
  removeMany(data) {
    return request("/cart/items", { method: "DELETE", data });
  }
};

export const orderApi = {
  create(data) {
    return request("/orders", { method: "POST", data });
  },
  list(params) {
    return request(`/orders${query(params)}`);
  },
  detail(orderId, uid) {
    return request(`/orders/${orderId}${query({ uid })}`);
  },
  pay(orderId, uid) {
    return request(`/orders/${orderId}/pay`, { method: "POST", data: { uid } });
  },
  alipayPay(orderId, uid) {
    return request(`/orders/${orderId}/alipay/pay`, { method: "POST", data: { uid } });
  },
  cancel(orderId, uid) {
    return request(`/orders/${orderId}/cancel`, { method: "POST", data: { uid } });
  },
  confirm(orderId, uid) {
    return request(`/orders/${orderId}/confirm`, { method: "POST", data: { uid } });
  }
};

export const adminApi = {
  login(data) {
    return request("/admin/login", { method: "POST", data });
  },
  logout(adminId) {
    return request("/admin/logout", { method: "POST", data: { adminId } });
  },
  categories() {
    return request("/admin/categories");
  },
  addRootCategory(data) {
    return request("/admin/categories/root", { method: "POST", data });
  },
  addChildCategory(data) {
    return request("/admin/categories/children", { method: "POST", data });
  },
  updateCategory(categoryId, data) {
    return request(`/admin/categories/${categoryId}`, { method: "PUT", data });
  },
  deleteCategory(categoryId, adminId) {
    return request(`/admin/categories/${categoryId}${query({ adminId })}`, { method: "DELETE" });
  },
  books(params = {}) {
    return request(`/admin/books${query(params)}`);
  },
  addBook(data) {
    return request("/admin/books", { method: "POST", data });
  },
  updateBook(bookId, data) {
    return request(`/admin/books/${bookId}`, { method: "PUT", data });
  },
  deleteBook(bookId, adminId) {
    return request(`/admin/books/${bookId}${query({ adminId })}`, { method: "DELETE" });
  },
  chapters(bookId) {
    return request(`/admin/books/${bookId}/chapters`);
  },
  chapterDetail(bookId, chapterId) {
    return request(`/admin/books/${bookId}/chapters/${chapterId}`);
  },
  addChapter(bookId, data) {
    return request(`/admin/books/${bookId}/chapters`, { method: "POST", data });
  },
  updateChapter(bookId, chapterId, data) {
    return request(`/admin/books/${bookId}/chapters/${chapterId}`, { method: "PUT", data });
  },
  deleteChapter(bookId, chapterId, adminId) {
    return request(`/admin/books/${bookId}/chapters/${chapterId}${query({ adminId })}`, { method: "DELETE" });
  },
  orders(params = {}) {
    return request(`/admin/orders${query(params)}`);
  },
  orderDetail(orderId) {
    return request(`/admin/orders/${orderId}`);
  },
  shipOrder(orderId, adminId) {
    return request(`/admin/orders/${orderId}/ship`, { method: "POST", data: { adminId } });
  },
  cancelOrder(orderId, adminId) {
    return request(`/admin/orders/${orderId}/cancel`, { method: "POST", data: { adminId } });
  },
  refundOrder(orderId, data) {
    return request(`/admin/orders/${orderId}/refund`, { method: "POST", data });
  }
};
