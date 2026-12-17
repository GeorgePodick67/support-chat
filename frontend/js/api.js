const API_BASE_URL = "";


async function request(endpoint, options = {}) {
  const token = localStorage.getItem("token");
  const isForm = options.body instanceof URLSearchParams;

  const headers = {
    ...(isForm ? {} : { "Content-Type": "application/json" }),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail[0]?.msg
      : data.detail || "Ошибка соединения с сервером";
    throw new Error(detail);
  }
  return data;
}

export async function registerUser(username, password) {
  return request("/auth/register", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
}

export async function loginUser(username, password) {
  const formData = new URLSearchParams();
  formData.append("username", username);
  formData.append("password", password);

  return request("/auth/login", {
    method: "POST",
    body: formData,
  });
}

export async function createSession() {
  return request("/chat/session", { method: "POST" });
}

export async function sendMessageToBot(sessionId, text) {
  return request("/chat/message", {
    method: "POST",
    body: JSON.stringify({ session_id: Number(sessionId), text }),
  });
}

export async function fetchHistory(sessionId) {
  return request(`/chat/history/${sessionId}`);
}
