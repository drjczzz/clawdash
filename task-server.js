#!/usr/bin/env node
/**
 * 任务管理服务 - 为仪表盘提供 REST API
 */

const http = require("http");
const fs = require("fs");
const path = require("path");

const PORT = 3456;
const TASKS_FILE = path.join(__dirname, "..", "memory", "tasks.json");

// 读取任务数据
function readTasks() {
  try {
    if (fs.existsSync(TASKS_FILE)) {
      return JSON.parse(fs.readFileSync(TASKS_FILE, "utf8"));
    }
  } catch(e) {
    console.error("Read error:", e);
  }
  return { tasks: {}, lastUpdated: new Date().toISOString() };
}

// 保存任务数据
function saveTasks(data) {
  try {
    fs.writeFileSync(TASKS_FILE, JSON.stringify(data, null, 2));
    return true;
  } catch(e) {
    console.error("Write error:", e);
    return false;
  }
}

// HTTP 请求处理
const server = http.createServer((req, res) => {
  // CORS 头
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  res.setHeader("Access-Control-Max-Age", "86400");
  
  // 处理 OPTIONS 预检请求
  if (req.method === 'OPTIONS') {
    res.writeHead(200);
    res.end();
    return;
  }
  
  const url = new URL(req.url, `http://localhost:${PORT}`);
  
  if (url.pathname === "/api/tasks" && req.method === "GET") {
    // 获取任务
    res.end(JSON.stringify(readTasks()));
  } else if (url.pathname === "/api/tasks" && req.method === "POST") {
    // 保存任务
    let body = "";
    req.on("data", chunk => body += chunk);
    req.on("end", () => {
      try {
        const data = JSON.parse(body);
        if (saveTasks(data)) {
          res.end(JSON.stringify({ ok: true }));
        } else {
          res.statusCode = 500;
          res.end(JSON.stringify({ error: "Failed to save" }));
        }
      } catch(e) {
        res.statusCode = 400;
        res.end(JSON.stringify({ error: "Invalid JSON" }));
      }
    });
  } else if (url.pathname === "/api/task" && req.method === "POST") {
    // 添加单个任务
    let body = "";
    req.on("data", chunk => body += chunk);
    req.on("end", () => {
      try {
        const { category, task } = JSON.parse(body);
        const data = readTasks();
        if (!data.tasks[category]) data.tasks[category] = [];
        data.tasks[category].unshift(task);
        saveTasks(data);
        res.end(JSON.stringify({ ok: true, task }));
      } catch(e) {
        res.statusCode = 400;
        res.end(JSON.stringify({ error: e.message }));
      }
    });
  } else if (url.pathname === "/health") {
    res.end(JSON.stringify({ status: "ok" }));
  } else {
    res.statusCode = 404;
    res.end(JSON.stringify({ error: "Not found" }));
  }
});

server.listen(PORT, () => {
  console.log(`🚀 任务服务已启动: http://localhost:${PORT}/api/tasks`);
});
