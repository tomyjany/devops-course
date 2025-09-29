const express = require("express");
const cors = require("cors");
const os = require("node:os");
const checkDiskSpace = require("check-disk-space").default;

const app = express();
app.use(cors());
app.use(express.json()); // for JSON bodies

const PORT = process.env.PORT || 8080;

function getUptimeHours() {
  return Math.floor(os.uptime() / 3600);
}
function getTimestamp() {
  return new Date().toISOString().replace(/\.\d{3}Z$/, "Z");
}

async function getDiskSpace() {
  const info = await checkDiskSpace("/");
  return Math.floor(info.free / (1024 * 1024)).toString();
}

const fs = require("node:fs/promises");

async function appendServiceLog(service_1_log) {
  await fs.appendFile("/vstorage", `${service_1_log}\n`, { encoding: "utf8" });
}

async function postLog(serviceLog) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10_000);

  try {
    const res = await fetch("http://storage:80/log", {
      method: "POST",
      headers: { "Content-Type": "text/plain; charset=utf-8" },
      body: serviceLog,
      signal: controller.signal,
    });

    if (!res.ok) throw new Error(`HTTP ${res.status} ${res.statusText}`);

    // If the server returns 204 No Content, this will just be ""
    const text = await res.text();
    return text;
  } finally {
    clearTimeout(timeout);
  }
}

app.post("/", async (req, res) => {
  try {
    const freeMB = await getDiskSpace("/");
    const log_message =
      `${getTimestamp()}: uptime ${getUptimeHours()} hours, ` +
      `free disk in root ${freeMB} MBytes`;
    await postLog(log_message);
    appendServiceLog(log_message).catch((err) => {
      console.error("Error appending to log file:", err);
    });
    res.type("text/plain; charset=utf-8").send(log_message);
  } catch (err) {
    res
      .status(500)
      .type("text/plain; charset=utf-8")
      .send(`Error: ${err?.message || err}`);
  }
});

app.get("/health", (req, res) => {
  res.json({ status: "ok", service: "node-express", time: new Date().toISOString() });
});

// Basic 404 handler for unknown routes
app.use((req, res) => {
  res.status(404).json({ error: "Not found" });
});

// Start server
app.listen(PORT, () => {
  console.log(`API listening on port ${PORT}`);
});
