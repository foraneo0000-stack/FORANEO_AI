
const form = document.querySelector("#chatForm");
const input = document.querySelector("#messageInput");
const messages = document.querySelector("#chatMessages");
const send = document.querySelector("#sendButton");

function addMessage(text, role) {
    const message = document.createElement("div");

    message.className = "message " + role;
    message.textContent = text;

    messages.appendChild(message);
    messages.scrollTop = messages.scrollHeight;

    return message;
}

async function askForaneo(text) {
    text = text.trim();

    if (!text) return;

    addMessage(text, "user");

    input.value = "";
    send.disabled = true;

    const waiting = addMessage(
        "FORANEO_AI is thinking...",
        "assistant"
    );

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: text
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "AI connection failed.");
        }

        waiting.textContent = data.reply ||
            "I couldn't generate an answer.";

    } catch (error) {
        waiting.textContent = error.message ||
            "Connection issue. Please try again.";

    } finally {
        send.disabled = false;
        input.focus();
    }
}

function sendSuggestion(text) {
    askForaneo(text);
}

form.addEventListener("submit", function(event) {
    event.preventDefault();
    askForaneo(input.value);
});

window.sendSuggestion = sendSuggestion;
