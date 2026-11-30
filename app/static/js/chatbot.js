/* ==========================================
   TRAVELSENSE - HOME CHATBOT
========================================== */

document.addEventListener("DOMContentLoaded", function () {

    const chatToggle = document.getElementById("homeChatToggle");
    const chatWindow = document.getElementById("homeChatWindow");
    const chatClose = document.getElementById("homeChatClose");
    const chatExpand = document.getElementById("homeChatExpand");

    const chatBody = document.getElementById("homeChatBody");
    const chatInput = document.getElementById("homeChatInput");
    const chatSend = document.getElementById("homeChatSend");

    // Pastikan semua elemen utama chatbot tersedia
    if (!chatToggle || !chatWindow || !chatBody || !chatInput || !chatSend) {
        console.warn("Elemen chatbot tidak ditemukan.");
        return;
    }

    /* =========================
       OPEN / CLOSE CHAT
    ========================= */

    chatToggle.addEventListener("click", function (event) {

        event.preventDefault();

        chatWindow.classList.toggle("active");

        if (chatWindow.classList.contains("active")) {
            chatInput.focus();
        }

    });


    /* =========================
       CLOSE CHAT
    ========================= */

    if (chatClose) {

        chatClose.addEventListener("click", function (event) {

            event.preventDefault();

            chatWindow.classList.remove("active");
            chatWindow.classList.remove("expanded");

            updateExpandButton();

        });

    }


    /* =========================
       EXPAND CHAT
    ========================= */

    if (chatExpand) {

        chatExpand.addEventListener("click", function (event) {

            event.preventDefault();

            chatWindow.classList.toggle("expanded");

            updateExpandButton();

        });

    }


    function updateExpandButton() {

        if (!chatExpand) return;

        const expanded = chatWindow.classList.contains("expanded");

        chatExpand.innerHTML = expanded
            ? '<i class="fa-solid fa-compress"></i>'
            : '<i class="fa-solid fa-expand"></i>';

        chatExpand.title = expanded
            ? "Perkecil chat"
            : "Perbesar chat";

    }


    /* =========================
       USER MESSAGE
    ========================= */

    function addUserMessage(message) {

        const wrapper = document.createElement("div");
        wrapper.className = "home-user-message";

        const bubble = document.createElement("div");
        bubble.className = "home-user-bubble";

        bubble.textContent = message;

        wrapper.appendChild(bubble);
        chatBody.appendChild(wrapper);

        scrollChatToBottom();

    }


    /* =========================
       BOT MESSAGE
    ========================= */

    function addBotMessage(message) {

        const wrapper = document.createElement("div");
        wrapper.className = "home-bot-message";

        const avatar = document.createElement("div");
        avatar.className = "home-chat-avatar small";

        const icon = document.createElement("i");
        icon.className = "fa-solid fa-compass";

        avatar.appendChild(icon);

        const bubble = document.createElement("div");
        bubble.className = "home-chat-bubble";

        bubble.style.whiteSpace = "pre-line";
        bubble.textContent = message;

        wrapper.appendChild(avatar);
        wrapper.appendChild(bubble);

        chatBody.appendChild(wrapper);

        scrollChatToBottom();

    }


    /* =========================
       SCROLL
    ========================= */

    function scrollChatToBottom() {

        chatBody.scrollTop = chatBody.scrollHeight;

    }


    /* =========================
       LOADING
    ========================= */

    function showLoading() {

        const loading = document.createElement("div");
        loading.className = "home-bot-message";
        loading.id = "homeChatLoading";

        const avatar = document.createElement("div");
        avatar.className = "home-chat-avatar small";

        avatar.innerHTML = '<i class="fa-solid fa-compass"></i>';

        const bubble = document.createElement("div");
        bubble.className = "home-chat-bubble";

        bubble.textContent = "Sedang mencari inspirasi... ✨";

        loading.appendChild(avatar);
        loading.appendChild(bubble);

        chatBody.appendChild(loading);

        scrollChatToBottom();

        return loading;

    }


    /* =========================
       SEND MESSAGE
    ========================= */

    async function sendHomeMessage(message) {

        message = message.trim();

        if (!message || chatSend.disabled) {
            return;
        }

        addUserMessage(message);

        chatInput.value = "";

        chatSend.disabled = true;
        chatInput.disabled = true;

        const loading = showLoading();

        try {

            const response = await fetch("/chat", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message
                })

            });

            // Jika sesi login sudah tidak berlaku
            if (response.redirected) {

                window.location.href = response.url;
                return;

            }

            if (!response.ok) {

                throw new Error("Gagal menghubungkan ke chatbot.");

            }

            const data = await response.json();

            loading.remove();

            addBotMessage(
                data.response || "Maaf, aku belum menemukan jawaban."
            );

        } catch (error) {

            if (loading) {
                loading.remove();
            }

            addBotMessage(
                "Maaf, koneksi sedang bermasalah. Silakan coba kembali. 😊"
            );

            console.error("Chatbot error:", error);

        } finally {

            chatSend.disabled = false;
            chatInput.disabled = false;

            chatInput.focus();

        }

    }


    /* =========================
       SEND BUTTON
    ========================= */

    chatSend.addEventListener("click", function () {

        sendHomeMessage(chatInput.value);

    });


    /* =========================
       ENTER KEY
    ========================= */

    chatInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {

            event.preventDefault();

            sendHomeMessage(chatInput.value);

        }

    });


    /* =========================
       QUICK SUGGESTIONS
    ========================= */

    window.sendHomeSuggestion = function (message) {

        sendHomeMessage(message);

    };

});