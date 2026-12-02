const fs = require("fs");
const path = require("path");

const distDir = path.join(__dirname, "dist");
fs.rmSync(distDir, { recursive: true, force: true });
fs.mkdirSync(distDir, { recursive: true });

const rawApiUrl =
  process.env.VITE_API_URL ||
  process.env.NEXT_PUBLIC_API_URL ||
  process.env.API_URL ||
  "";
const apiUrl = rawApiUrl.trim().replace(/\/+$/, "");

fs.writeFileSync(
  path.join(distDir, "config.js"),
  `window.__REVERSI_CONFIG__ = ${JSON.stringify({ API_URL: apiUrl })};\n`,
  "utf8"
);

for (const file of ["index.html", "styles.css", "app.js"]) {
  fs.copyFileSync(path.join(__dirname, file), path.join(distDir, file));
}

console.log(`Built frontend to dist/ (API_URL=${apiUrl || "<not set>"})`);
