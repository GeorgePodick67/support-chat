const chatWindow = document.getElementById("chatWindow");
const typingIndicator = document.getElementById("typingIndicator");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const chatError = document.getElementById("chatError");

export function renderMessage(sender, text, createdAt = new Date().toISOString()) {
  const msgDiv = document.createElement("div");
  msgDiv.classList.add("message", sender);

  const textSpan = document.createElement("span");
  textSpan.textContent = text;

  const timeSpan = document.createElement("span");
  timeSpan.classList.add("message-time");
  const date = new Date(createdAt);
  timeSpan.textContent = date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

  msgDiv.append(textSpan, timeSpan);
  chatWindow.appendChild(msgDiv);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

export function clearChatWindow() {
  chatWindow.innerHTML = "";
}

export function setTypingState(isTyping) {
  typingIndicator.classList.toggle("hidden", !isTyping);
  messageInput.disabled = isTyping;
  sendBtn.disabled = isTyping;
  if (!isTyping) {
    messageInput.focus();
  }
}

export function showChatError(message = "") {
  chatError.textContent = message;
}
