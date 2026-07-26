const form = document.querySelector("#chat-form");
const input = document.querySelector("#message-input");
const sendButton = document.querySelector("#send-button");
const messages = document.querySelector("#messages");
const loading = document.querySelector("#loading");
const newChat = document.querySelector("#new-chat");

const sessionKey = "operations-assistant-session";
let sessionId = localStorage.getItem(sessionKey);
let requestActive = false;

if (!sessionId) {
  sessionId = crypto.randomUUID ? crypto.randomUUID() : `session-${Date.now()}`;
  localStorage.setItem(sessionKey, sessionId);
}

function setActive(active) {
  requestActive = active;
  input.disabled = active;
  sendButton.disabled = active;
  document.querySelectorAll(".confirmation-actions button").forEach((button) => {
    button.disabled = active || button.dataset.consumed === "true";
  });
  loading.hidden = !active;
  if (!active) input.focus();
}

function consumeConfirmationActions() {
  document.querySelectorAll(".confirmation-actions button").forEach((button) => {
    button.dataset.consumed = "true";
    button.disabled = true;
  });
}

function appendMessage(role, text, options = {}) {
  const article = document.createElement("article");
  article.className = `message ${role}-message`;
  if (options.success) article.classList.add("success-message");
  if (options.error) article.classList.add("error-message");

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = role === "user" ? "You" : "AI";

  const body = document.createElement("div");
  body.className = "message-body";
  const paragraph = document.createElement("p");
  paragraph.textContent = text;
  body.appendChild(paragraph);

  if (options.sources?.length) {
    const evidence = document.createElement("details");
    evidence.className = "evidence";
    const summary = document.createElement("summary");
    summary.textContent = `Supporting policy evidence (${options.sources.length})`;
    evidence.appendChild(summary);
    options.sources.forEach((source) => {
      const item = document.createElement("blockquote");
      item.textContent = `${source.section}: ${source.excerpt}`;
      evidence.appendChild(item);
    });
    body.appendChild(evidence);
  }

  if (options.confirmationRequired) {
    const actions = document.createElement("div");
    actions.className = "confirmation-actions";
    actions.appendChild(actionButton("Confirm and submit", "confirm", "primary-button"));
    actions.appendChild(actionButton("Cancel", "cancel", "secondary-button"));
    body.appendChild(actions);
  }

  article.appendChild(avatar);
  article.appendChild(body);
  messages.appendChild(article);
  messages.scrollTop = messages.scrollHeight;
}

function actionButton(label, value, className) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = className;
  button.textContent = label;
  button.addEventListener("click", () => sendMessage(value));
  return button;
}

async function sendMessage(message) {
  const text = message.trim();
  if (!text || requestActive) return;

  consumeConfirmationActions();
  appendMessage("user", text);
  input.value = "";
  setActive(true);
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message: text }),
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error?.message || "The request could not be completed.");
    }
    appendMessage("assistant", payload.message, {
      sources: payload.sources,
      confirmationRequired: payload.confirmation_required,
      success: payload.success,
      error: payload.error,
    });
  } catch (error) {
    appendMessage("assistant", error.message || "Something went wrong. Please try again.", {
      error: true,
    });
  } finally {
    setActive(false);
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(input.value);
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

newChat.addEventListener("click", () => {
  localStorage.removeItem(sessionKey);
  window.location.reload();
});
