
(function() {

    const script = document.currentScript;

    if (!script) return;

    const apiKey = script.dataset.foraneoKey || "";
    const server = new URL(script.src).origin;

    const wrapper = document.createElement("div");

    wrapper.style.cssText = `
        position:fixed;
        right:18px;
        bottom:18px;
        z-index:999999;
        font-family:Arial,sans-serif;
    `;

    const openButton = document.createElement("button");

    openButton.textContent = "Chat with FORANEO_AI";

    openButton.style.cssText = `
        background:#168bd2;
        color:white;
        border:0;
        border-radius:25px;
        padding:14px 18px;
        font-weight:bold;
        cursor:pointer;
    `;

    const panel = document.createElement("section");

    panel.style.cssText = `
        display:none;
        width:min(350px,calc(100vw - 36px));
        height:440px;
        background:white;
        border:1px solid #cfe8f8;
        border-radius:16px;
        margin-bottom:10px;
        overflow:hidden;
    `;

    const heading = document.createElement("div");

    heading.textContent = "FORANEO_AI";

    heading.style.cssText = `
        background:#168bd2;
        color:white;
        padding:14px;
        font-weight:bold;
    `;

    const chat = document.createElement("div");

    chat.style.cssText = `
        height:320px;
        overflow:auto;
        padding:12px;
        white-space:pre-wrap;
        font-size:14px;
    `;

    chat.textContent = "What's good? How can I help?";

    const form = document.createElement("form");

    form.style.cssText = `
        display:flex;
        gap:6px;
        padding:8px;
    `;

    const input = document.createElement("input");

    input.placeholder = "Message FORANEO_AI";

    input.style.cssText = `
        flex:1;
        min-width:0;
        padding:10px;
        border:1px solid #cfe8f8;
        border-radius:8px;
    `;

    const send = document.createElement("button");

    send.textContent = "Send";

    form.append(input, send);

    panel.append(heading, chat, form);

    openButton.onclick = function() {
        panel.style.display =
            panel.style.display === "none" ? "block" : "none";
    };

    form.onsubmit = async function(event) {

        event.preventDefault();

        const message = input.value.trim();

        if (!message) return;

        chat.textContent += "\nYou: " + message;

        input.value = "";

        try {

            const response = await fetch(server + "/api/chat", {
                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "X-FORANEO-KEY": apiKey
                },

                body: JSON.stringify({
                    message: message
                })
            });

            const data = await response.json();

            chat.textContent +=
                "\nFORANEO_AI: " +
                (data.reply || data.error || "Unavailable.");

        } catch (error) {

            chat.textContent += "\nConnection error.";
        }

        chat.scrollTop = chat.scrollHeight;
    };

    wrapper.append(panel, openButton);

    document.body.appendChild(wrapper);

})();
