/**
 * TravelMate – Global AI Copilot Floating Assistant Widget
 * Enables instant conversational AI travel assistance across all pages.
 */

document.addEventListener("DOMContentLoaded", function () {
    const aiWidget = document.getElementById("travelmateAiWidget");
    const aiTrigger = document.getElementById("travelmateAiTrigger");
    const aiCloseBtn = document.getElementById("aiWidgetCloseBtn");
    const aiMessages = document.getElementById("widgetAiMessages");
    const aiForm = document.getElementById("widgetAiForm");
    const aiInput = document.getElementById("widgetAiInput");
    const aiTyping = document.getElementById("widgetAiTyping");
    const widgetPromptChips = document.querySelectorAll(".widget-prompt-chip");

    if (!aiTrigger || !aiWidget) return;

    let widgetHistory = [];

    // Toggle widget
    aiTrigger.addEventListener("click", function () {
        aiWidget.classList.toggle("open");
        if (aiWidget.classList.contains("open")) {
            setTimeout(() => aiInput && aiInput.focus(), 200);
        }
    });

    if (aiCloseBtn) {
        aiCloseBtn.addEventListener("click", function () {
            aiWidget.classList.remove("open");
        });
    }

    // Append message helper
    function appendWidgetMessage(role, text, provider = null) {
        const isUser = role === "user";
        const msgDiv = document.createElement("div");
        msgDiv.className = `widget-msg ${isUser ? "user" : "assistant"} d-flex gap-2 mb-2 ${isUser ? "justify-content-end" : ""}`;

        let rendered = text;
        if (!isUser && typeof marked !== "undefined") {
            try {
                rendered = marked.parse(text);
            } catch (e) {
                rendered = text.replace(/\n/g, "<br>");
            }
        } else {
            rendered = `<p class="mb-0">${text.replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/\n/g, "<br>")}</p>`;
        }

        const icon = isUser
            ? `<div class="widget-avatar user flex-shrink-0 bg-secondary text-white rounded-circle d-flex align-items-center justify-content-center" style="width:28px;height:28px;font-size:0.75rem;"><i class="bi bi-person"></i></div>`
            : `<div class="widget-avatar ai flex-shrink-0 bg-primary text-white rounded-circle d-flex align-items-center justify-content-center" style="width:28px;height:28px;font-size:0.75rem;"><i class="bi bi-robot"></i></div>`;

        const bubble = `<div class="widget-bubble ${isUser ? "bg-primary text-white" : "bg-white text-dark border shadow-sm"} p-2 px-3 rounded-4" style="max-width:85%;font-size:0.85rem;">${rendered}</div>`;

        msgDiv.innerHTML = isUser ? `${bubble}${icon}` : `${icon}${bubble}`;
        aiMessages.appendChild(msgDiv);
        aiMessages.scrollTop = aiMessages.scrollHeight;
    }

    async function sendWidgetMessage(text) {
        if (!text || !text.trim()) return;
        const msg = text.trim();

        appendWidgetMessage("user", msg);
        widgetHistory.push({ role: "user", content: msg });

        if (aiInput) aiInput.value = "";
        if (aiTyping) aiTyping.classList.remove("d-none");
        aiMessages.scrollTop = aiMessages.scrollHeight;

        try {
            const res = await fetch("/api/ai/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    message: msg,
                    history: widgetHistory.slice(-4)
                })
            });

            const data = await res.json();
            if (aiTyping) aiTyping.classList.add("d-none");

            if (data.success) {
                appendWidgetMessage("assistant", data.reply, data.provider);
                widgetHistory.push({ role: "assistant", content: data.reply });
            } else {
                appendWidgetMessage("assistant", data.reply || "Sorry, I had trouble answering. Please ask again!");
            }
        } catch (err) {
            if (aiTyping) aiTyping.classList.add("d-none");
            appendWidgetMessage("assistant", "⚠️ Connection error. Please try again.");
        }
    }

    if (aiForm) {
        aiForm.addEventListener("submit", function (e) {
            e.preventDefault();
            sendWidgetMessage(aiInput.value);
        });
    }

    widgetPromptChips.forEach(chip => {
        chip.addEventListener("click", function () {
            sendWidgetMessage(this.getAttribute("data-prompt"));
        });
    });

    // Global listener for "Ask AI about this place" buttons
    document.addEventListener("click", function (e) {
        const askAiTrigger = e.target.closest(".btn-ask-ai");
        if (askAiTrigger) {
            const dest = askAiTrigger.getAttribute("data-destination") || "this destination";
            const topic = askAiTrigger.getAttribute("data-topic") || "overview";
            let query = `Tell me the best highlights, travel tips, and budget for ${dest}`;
            if (topic === "food") query = `What are the most famous local dishes and street foods in ${dest}?`;
            if (topic === "packing") query = `What are the essential packing items for ${dest}?`;
            if (topic === "itinerary") query = `Suggest a 3-day itinerary for ${dest}`;

            if (!aiWidget.classList.contains("open")) {
                aiWidget.classList.add("open");
            }
            sendWidgetMessage(query);
        }
    });
});
