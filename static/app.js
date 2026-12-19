const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const chatMessages = document.getElementById("chatMessages");
const quickPrompts = document.getElementById("quickPrompts");
const clearChatBtn = document.getElementById("clearChatBtn");
const engineStatus = document.getElementById("engineStatus");

// Load sample FAQ prompts into the sidebar
async function loadQuickPrompts() {
  try {
    const res = await fetch("/api/faqs");
    const data = await res.json();

    if (data.groq_enabled) {
      engineStatus.textContent = "● Hybrid NLP + Groq AI Online";
    } else {
      engineStatus.textContent = "● NLP Engine Online (Add GROQ_API_KEY in .env for AI Fallback)";
    }

    const featuredIds = [13, 2, 3, 4, 6, 14];
    const sampleFaqs = data.faqs.filter((f) => featuredIds.includes(f.id));

    sampleFaqs.forEach((faq) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "quick-btn";
      btn.textContent = faq.question;
      btn.addEventListener("click", () => sendMessage(faq.question));
      quickPrompts.appendChild(btn);
    });
  } catch (err) {
    console.error("Failed to load FAQs:", err);
  }
}

function appendMessage(text, sender, metaText = "", suggestions = []) {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${sender}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  wrapper.appendChild(bubble);

  if (suggestions && suggestions.length > 0) {
    const chipsDiv = document.createElement("div");
    chipsDiv.className = "suggestion-chips";
    suggestions.forEach((q) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "chip";
      chip.textContent = q;
      chip.addEventListener("click", () => sendMessage(q));
      chipsDiv.appendChild(chip);
    });
    wrapper.appendChild(chipsDiv);
  }

  if (metaText) {
    const meta = document.createElement("span");
    meta.className = "meta";
    meta.textContent = metaText;
    wrapper.appendChild(meta);
  }

  chatMessages.appendChild(wrapper);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function sendMessage(text) {
  const cleaned = text.trim();
  if (!cleaned) return;

  appendMessage(cleaned, "user", "You");
  userInput.value = "";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: cleaned }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Chatbot error");
    }

    const confidencePct = Math.round(data.confidence * 100);
    let meta = "";
    if (data.category.startsWith("Groq AI")) {
      meta = `${data.category} • FAQ Similarity: ${confidencePct}%`;
    } else if (data.matched_question) {
      meta = `${data.category} • Similarity: ${confidencePct}%`;
    } else {
      meta = `Low Match (${confidencePct}%)`;
    }

    appendMessage(data.answer, "bot", meta, data.suggestions);
  } catch (err) {
    appendMessage(`Error: ${err.message}`, "bot", "System Error");
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(userInput.value);
});

clearChatBtn.addEventListener("click", () => {
  chatMessages.innerHTML = `
    <div class="message bot">
      <div class="bubble">
        Chat cleared! Ask me anything about the CodeAlpha AI Internship or any general AI question.
      </div>
      <span class="meta">System • Ready</span>
    </div>
  `;
});

loadQuickPrompts();
