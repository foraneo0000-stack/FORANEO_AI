
const form = document.querySelector("#chatForm");
const input = document.querySelector("#message");
const messages = document.querySelector("#messages");
const send = document.querySelector("#send");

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
        "Taking a moment to think...",
        "bot"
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

        waiting.textContent =
            data.reply ||
            data.error ||
            "I could not complete that answer.";

    } catch (error) {
        waiting.textContent =
            "Connection issue. Check that FORANEO_AI is online.";

    } finally {
        send.disabled = false;
        input.focus();
    }
}

form.addEventListener("submit", function(event) {
    event.preventDefault();
    askForaneo(input.value);
});

document.querySelectorAll("[data-prompt]").forEach(button => {
    button.addEventListener("click", function() {
        askForaneo(button.dataset.prompt);
    });
});

input.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        form.requestSubmit();
    }
});
