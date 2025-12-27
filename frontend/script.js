let currentVideoId = null;

async function getTranscript() {
  const url = document.getElementById("urlInput").value;
  const output = document.getElementById("output");

  if (!url) {
    alert("Please enter a YouTube URL.");
    return;
  }

  currentVideoId = extractVideoId(url);
  if (!currentVideoId) {
    alert("Invalid YouTube URL.");
    return;
  }

  output.textContent = "Loading...";

  try {
    const res = await fetch("http://localhost:8000/api/transcript", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail);

    output.textContent = "";

    // Loop through chunks
    data.chunks.forEach((chunk, i) => {
      output.textContent += `--- Chunk ${i + 1} ---\n`;
      output.textContent += `Text: ${chunk.text}\n`;
      output.textContent += `Embedding length: ${chunk.embedding.length}\n`;
      output.textContent += `Embedding (first 10 values): [${chunk.embedding.slice(0,10).join(", ")}]\n\n`;
    });

  } catch (err) {
    output.textContent = "Error: " + err.message;
  }
}

function extractVideoId(url) {
  const match = url.match(/(?:v=|\/)([0-9A-Za-z_-]{11})/);
  return match ? match[1] : null;
}

function appendMessage(role, text) {
  const chatBox = document.getElementById("chatBox");
  const div = document.createElement("div");

  div.className = role === "user" ? "chat-user" : "chat-bot";
  div.textContent = (role === "user" ? "You: " : "Bot: ") + text;

  chatBox.appendChild(div);
  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
  const input = document.getElementById("chatInput");
  const message = input.value.trim();

  if (!message) return; // Only check for empty messages

  appendMessage("user", message);
  input.value = "";

  try {
    const res = await fetch("http://localhost:8000/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        // If no video loaded, backend will just use the existing in-memory vector store
        video_id: currentVideoId || "default",
        message: message
      })
    });

    const data = await res.json();
    appendMessage("bot", data.answer);

  } catch (err) {
    appendMessage("bot", "Error: " + err.message);
  }
}
