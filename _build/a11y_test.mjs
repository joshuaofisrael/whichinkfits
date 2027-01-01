import { chromium } from "playwright";
import { createServer } from "http";
import { readFile } from "fs/promises";
import { join, extname } from "path";
import { fileURLToPath } from "url";
import { pathToFileURL } from "url";

const ROOT = join(fileURLToPath(new URL(".", import.meta.url)), "..");
const axePath = join(ROOT, "node_modules", "axe-core", "axe.min.js");
const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
};

async function startLocal() {
  const server = createServer(async (req, res) => {
    let path = decodeURIComponent((req.url || "/").split("?")[0]);
    if (path.endsWith("/")) path += "index.html";
    if (path === "/") path = "/index.html";
    try {
      const body = await readFile(join(ROOT, path.replace(/^\//, "")));
      res.writeHead(200, { "Content-Type": MIME[extname(path)] || "application/octet-stream" });
      res.end(body);
    } catch {
      res.writeHead(404);
      res.end("missing");
    }
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  return { server, origin: `http://127.0.0.1:${server.address().port}` };
}

const pages = ["/", "/privacy/", "/printers/hp/deskjet-2755e/", "/ad-disclosure/", "/disclaimer/"];
const { server, origin } = await startLocal();
const browser = await chromium.launch({ headless: true });
const out = [];
try {
  for (const p of pages) {
    const page = await browser.newPage();
    await page.goto(origin + p, { waitUntil: "networkidle" });
    await page.addScriptTag({ path: axePath });
    const result = await page.evaluate(async () => await axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] }));
    out.push({
      path: p,
      violations: result.violations.map((v) => ({
        id: v.id,
        impact: v.impact,
        help: v.help,
        nodes: v.nodes.length,
      })),
      passes: result.passes.length,
    });
    await page.close();
  }
} finally {
  await browser.close();
  server.close();
}
console.log(JSON.stringify({ note: "Automated axe-core only; not a conformance claim.", pages: out }, null, 2));
const serious = out.flatMap((p) => p.violations.filter((v) => v.impact === "critical" || v.impact === "serious"));
process.exit(serious.length ? 1 : 0);
