const chatPanel = document.getElementById("chatPanel");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const quickActions = document.getElementById("quickActions");

function splitNonEmptyLines(text) {
  return String(text || "")
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean);
}

function parseMarkdownTable(text) {
  const lines = splitNonEmptyLines(text);
  if (lines.length < 3) {
    return null;
  }

  const header = lines[0];
  const separator = lines[1];
  const hasPipes = header.includes("|") && separator.includes("|");
  const looksLikeSeparator = /^[\|\-:\s]+$/.test(separator);
  if (!hasPipes || !looksLikeSeparator) {
    return null;
  }

  const rowLines = lines.slice(2).filter((line) => line.includes("|"));
  if (!rowLines.length) {
    return null;
  }

  const splitCells = (line) =>
    line
      .split("|")
      .map((cell) => cell.trim())
      .filter((cell, idx, arr) => !(idx === 0 && cell === "") && !(idx === arr.length - 1 && cell === ""));

  const headers = splitCells(header);
  const rows = rowLines.map(splitCells).filter((row) => row.length);
  if (!headers.length || !rows.length) {
    return null;
  }

  return { headers, rows };
}

function parseNumberedList(text) {
  const lines = splitNonEmptyLines(text);
  const items = lines
    .map((line) => line.match(/^\d+[\.)]\s+(.*)$/))
    .filter(Boolean)
    .map((match) => match[1].trim());
  return items.length >= 2 && items.length === lines.length ? items : null;
}

function parseBulletList(text) {
  const lines = splitNonEmptyLines(text);
  const items = lines
    .map((line) => line.match(/^[-*]\s+(.*)$/))
    .filter(Boolean)
    .map((match) => match[1].trim());
  return items.length >= 2 && items.length === lines.length ? items : null;
}

function parseKeyValueRows(text) {
  const lines = splitNonEmptyLines(text);
  const rows = lines
    .map((line) => {
      const idx = line.indexOf(":");
      if (idx <= 0 || idx >= line.length - 1) {
        return null;
      }
      return [line.slice(0, idx).trim(), line.slice(idx + 1).trim()];
    })
    .filter(Boolean);

  return rows.length >= 2 && rows.length === lines.length ? rows : null;
}

function buildTable(headers, rows) {
  const wrapper = document.createElement("div");
  wrapper.className = "table-wrap";

  const table = document.createElement("table");
  table.className = "assistant-table";

  const thead = document.createElement("thead");
  const headRow = document.createElement("tr");
  headers.forEach((header) => {
    const th = document.createElement("th");
    th.textContent = header;
    headRow.appendChild(th);
  });
  thead.appendChild(headRow);
  table.appendChild(thead);

  const tbody = document.createElement("tbody");
  rows.forEach((row) => {
    const tr = document.createElement("tr");
    row.forEach((cell) => {
      const td = document.createElement("td");
      td.textContent = cell;
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);

  wrapper.appendChild(table);
  return wrapper;
}

function buildList(items, ordered = false) {
  const list = document.createElement(ordered ? "ol" : "ul");
  list.className = "assistant-list";
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    list.appendChild(li);
  });
  return list;
}

function buildKeyValueTable(rows) {
  return buildTable(["Field", "Value"], rows);
}

function renderAssistantContent(target, text) {
  const table = parseMarkdownTable(text);
  if (table) {
    target.appendChild(buildTable(table.headers, table.rows));
    return;
  }

  const numbered = parseNumberedList(text);
  if (numbered) {
    target.appendChild(buildList(numbered, true));
    return;
  }

  const bullets = parseBulletList(text);
  if (bullets) {
    target.appendChild(buildList(bullets, false));
    return;
  }

  const keyValues = parseKeyValueRows(text);
  if (keyValues) {
    target.appendChild(buildKeyValueTable(keyValues));
    return;
  }

  target.textContent = text;
}

function appendMessage(role, text) {
  const empty = chatPanel.querySelector(".empty");
  if (empty) {
    empty.remove();
  }

  const bubble = document.createElement("div");
  bubble.className = `message ${role}`;
  if (role === "assistant") {
    renderAssistantContent(bubble, text);
  } else {
    bubble.textContent = text;
  }
  chatPanel.appendChild(bubble);
  chatPanel.scrollTop = chatPanel.scrollHeight;
}

async function sendMessage(prompt) {
  const text = String(prompt || "").trim();
  if (!text) {
    return;
  }

  appendMessage("user", text);
  messageInput.value = "";

  const pending = document.createElement("div");
  pending.className = "message assistant";
  pending.textContent = "Thinking...";
  chatPanel.appendChild(pending);
  chatPanel.scrollTop = chatPanel.scrollHeight;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });

    const data = await response.json();
    pending.remove();

    if (!response.ok) {
      appendMessage("assistant", `Error: ${data.error || "Request failed."}`);
      return;
    }

    appendMessage("assistant", data.answer || "I could not generate a response.");
  } catch (err) {
    pending.remove();
    appendMessage("assistant", `Error: ${err.message}`);
  }
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(messageInput.value);
});

quickActions.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-prompt]");
  if (!button) {
    return;
  }
  sendMessage(button.dataset.prompt);
});