const state = {
    assessmentId: null,
    profile: {sex: null, smoker: null},
};

const screens = {
    preliminary: document.getElementById("screen-preliminary"),
    chat: document.getElementById("screen-chat"),
    evaluating: document.getElementById("screen-evaluating"),
    summary: document.getElementById("screen-summary"),
};

function showScreen(name) {
    Object.values(screens).forEach((el) => el.classList.remove("active"));
    screens[name].classList.add("active");
}

/* ---------- Preliminary form ---------- */
document.querySelectorAll(".toggle-group").forEach((group) => {
    const name = group.dataset.name;
    group.querySelectorAll(".toggle").forEach((btn) => {
        btn.addEventListener("click", () => {
            group.querySelectorAll(".toggle").forEach((b) => b.classList.remove("selected"));
            btn.classList.add("selected");
            state.profile[name] = btn.dataset.value;
        });
    });
});

document.getElementById("preliminary-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.target;
    const age = parseInt(form.age.value, 10);
    const coverage = parseFloat(form.coverage.value);
    const sex = state.profile.sex;
    const smoker = state.profile.smoker;

    if (!sex || smoker === null) {
        alert("Please select your sex and smoking status.");
        return;
    }

    const submitBtn = form.querySelector("button[type=submit]");
    submitBtn.disabled = true;

    const res = await fetch("/api/assessment", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            age,
            sex,
            smoker: smoker === "true",
            coverage,
        }),
    });
    const data = await res.json();
    state.assessmentId = data.id;

    showScreen("chat");
    await sendChat("");
});

/* ---------- Chat ---------- */
function addMessage(text, role) {
    const el = document.createElement("div");
    el.className = `message ${role}`;
    el.textContent = text;
    const messages = document.getElementById("messages");
    messages.appendChild(el);
    messages.scrollTop = messages.scrollHeight;
}

function showTypingIndicator() {
    const el = document.createElement("div");
    el.className = "message ai typing";
    el.id = "typing-indicator";
    el.innerHTML = '<span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span>';
    const messages = document.getElementById("messages");
    messages.appendChild(el);
    messages.scrollTop = messages.scrollHeight;
}

function hideTypingIndicator() {
    document.getElementById("typing-indicator")?.remove();
}

async function sendChat(userMessage) {
    const input = document.getElementById("chat-input");
    const form = document.getElementById("chat-form");
    const btn = form.querySelector("button[type=submit]");
    input.disabled = true;
    btn.disabled = true;

    if (userMessage) {
        addMessage(userMessage, "user");
    }

    showTypingIndicator();

    const res = await fetch(`/api/assessments/${state.assessmentId}/chat/user`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({user_message: userMessage}),
    });
    const data = await res.json();

    hideTypingIndicator();
    addMessage(data.bot_message, "ai");

    if (data.end_conversation) {
        startEvaluation();
        return;
    }

    input.disabled = false;
    btn.disabled = false;
    input.value = "";
    input.focus();
}

document.getElementById("chat-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const input = document.getElementById("chat-input");
    const text = input.value.trim();
    if (!text) return;
    await sendChat(text);
});

/* ---------- Evaluation ---------- */
async function startEvaluation() {
    showScreen("evaluating");

    fetch(`/api/assessments/${state.assessmentId}/evaluate`, {method: "POST"});

    while (true) {
        await new Promise((r) => setTimeout(r, 1000));
        const res = await fetch(`/api/assessments/${state.assessmentId}/progress`);
        const data = await res.json();
        if (data.evaluation_complete) break;
    }

    await showSummary();
}

/* ---------- Summary ---------- */
const STATUS_CLASSES = {
    "Eligible": "eligible",
    "Ineligible": "ineligible",
    "Requires Additional Information": "additional-info",
    "Requires Human Assessment": "human-assessment",
};

async function showSummary() {
    const res = await fetch(`/api/assessments/${state.assessmentId}/summary`);
    const data = await res.json();

    document.getElementById("justification").textContent = data.eligbility_justification;
    const statusEl = document.getElementById("status-value");
    statusEl.textContent = data.eligibility_status;
    const cls = STATUS_CLASSES[data.eligibility_status] || "";
    statusEl.className = `status-value ${cls}`;

    showScreen("summary");
}
