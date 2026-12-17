import {
  createSession,
  fetchHistory,
  loginUser,
  registerUser,
  sendMessageToBot,
} from "./api.js";
import {
  clearChatWindow,
  renderMessage,
  setTypingState,
  showChatError,
} from "./ui.js";

const authSection = document.getElementById("authSection");
const chatSection = document.getElementById("chatSection");
const authForm = document.getElementById("authForm");
const authError = document.getElementById("authError");
const messageForm = document.getElementById("messageForm");
const messageInput = document.getElementById("messageInput");
const clearChatBtn = document.getElementById("clearChatBtn");
const logoutBtn = document.getElementById("logoutBtn");

function switchToChatView() {
  authSection.classList.add("hidden");
  chatSection.classList.remove("hidden");
  logoutBtn.classList.remove("hidden");
}

function switchToAuthView() {
  authSection.classList.remove("hidden");
  chatSection.classList.add("hidden");
  logoutBtn.classList.add("hidden");
}

async function initChatSession() {
  clearChatWindow();
  let sessionId = localStorage.getItem("session_id");

  if (sessionId) {
    try {
      const messages = await fetchHistory(sessionId);
      if (messages.length === 0) {
        renderMessage("bot", "Здравствуйте! Спросите про заказ, возврат или оператора.");
      } else {
        messages.forEach((m) => renderMessage(m.sender, m.text, m.created_at));
      }
      return;
    } catch {
      localStorage.removeItem("session_id");
    }
  }

  const session = await createSession();
  localStorage.setItem("session_id", session.id);
  renderMessage("bot", "Здравствуйте! Спросите про заказ, возврат или оператора.");
}

authForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  authError.textContent = "";

  const mode = event.submitter?.dataset.mode || "login";
  const username = document.getElementById("usernameInput").value.trim();
  const password = document.getElementById("passwordInput").value.trim();

  if (username.length < 3 || password.length < 4) {
    authError.textContent = "Логин должен быть от 3 символов, пароль — от 4.";
    return;
  }

  try {
    if (mode === "register") {
      await registerUser(username, password);
    }
    const data = await loginUser(username, password);
    localStorage.setItem("token", data.access_token);
    switchToChatView();
    await initChatSession();
  } catch (err) {
    authError.textContent = err.message;
  }
});

messageForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showChatError("");

  const text = messageInput.value.trim();
  if (!text) {
    showChatError("Введите текст сообщения перед отправкой.");
    return;
  }

  const sessionId = localStorage.getItem("session_id");
  renderMessage("user", text);
  messageInput.value = "";
  setTypingState(true);

  try {
    const response = await sendMessageToBot(sessionId, text);
    await new Promise((resolve) => setTimeout(resolve, 700));
    renderMessage("bot", response.bot_message.text, response.bot_message.created_at);
  } catch (err) {
    showChatError(err.message);
  } finally {
    setTypingState(false);
  }
});

clearChatBtn.addEventListener("click", async () => {
  showChatError("");
  try {
    const session = await createSession();
    localStorage.setItem("session_id", session.id);
    clearChatWindow();
    renderMessage("bot", "Чат очищен. Чем я могу вам помочь?");
  } catch (err) {
    showChatError("Не удалось очистить чат: " + err.message);
  }
});

logoutBtn.addEventListener("click", () => {
  localStorage.removeItem("token");
  localStorage.removeItem("session_id");
  clearChatWindow();
  switchToAuthView();
});

window.addEventListener("DOMContentLoaded", async () => {
  if (localStorage.getItem("token")) {
    try {
      switchToChatView();
      await initChatSession();
    } catch {
      localStorage.removeItem("token");
      switchToAuthView();
    }
  }
});
