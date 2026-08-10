const path = require("path");

const PYTHON = path.join(__dirname, "venv", "bin", "python3");

module.exports = {
  apps: [
    {
      name: "mcp-server-a",
      cwd: "./mcp-server-a",
      script: "server.py",
      interpreter: PYTHON,
    },
    {
      name: "mcp-server-b",
      cwd: "./mcp-server-b",
      script: "server.py",
      interpreter: PYTHON,
    },
    {
      name: "mcp-server-c",
      cwd: "./mcp-server-c",
      script: "server.py",
      interpreter: PYTHON,
    },
    {
      name: "host",
      cwd: "./host",
      script: "main.py",
      interpreter: PYTHON,
    },
  ],
};
