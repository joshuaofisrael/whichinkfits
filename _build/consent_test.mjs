import { chromium } from "playwright";
import { createServer } from "http";
import { readFile } from "fs/promises";
import { join, extname } from "path";
import { fileURLToPath } from "url";

const ROOT = join(fileURLToPath(new URL(".", import.meta.url)), "..");
const TRACK = [
  "googletagmanager.com",
  "google-analytics.com",
  "pagead2.googlesyndication.com",
  "adsbygoogle",
  "doubleclick.net",
  "fundingchoicesmessages.google.com",
  "static.cloudflareinsights.com/beacon.min.js",
];

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".txt": "text/plain; charset=utf-8",
  ".xml": "application/xml",
  ".json": "application/json",
};

function isTrack(url) {
  const u = url.toLowerCase();
  return TRACK.some((t) => u.includes(t));
}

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
  const { port } = server.address();
  return { server, origin: `http://127.0.0.1:${port}` };
}

async function snapshot(page, label) {
  await page.waitForTimeout(1500);
  const cookies = await page.context().cookies();
  const localStorage = await page.evaluate(() => {
    const o = {};
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i);
      o[k] = localStorage.getItem(k);
    }
    return o;
  });
  return { label, cookies: cookies.map((c) => c.name + "=" + c.domain), localStorage };
}

async function runScenario({ name, baseURL, locale, timezoneId, gpc, injectGpc }) {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    locale,
    timezoneId,
    extraHTTPHeaders: gpc ? { "Sec-GPC": "1" } : {},
  });
  if (injectGpc) {
    await context.addInitScript(() => {
      Object.defineProperty(navigator, "globalPrivacyControl", { get: () => true });
    });
  }
  const hits = [];
  context.on("request", (req) => {
    if (isTrack(req.url())) hits.push(req.url());
  });
  const page = await context.newPage();
  const phases = [];

  await page.goto(baseURL + "/", { waitUntil: "networkidle" });
  phases.push({ ...(await snapshot(page, "before_interaction")), track: [...hits] });
  hits.length = 0;

  const reject = page.locator("#consent-reject");
  if (await reject.count()) {
    if (await page.locator("#consent-banner").isVisible()) {
      await reject.click();
      await page.waitForTimeout(1200);
    }
  }
  phases.push({ ...(await snapshot(page, "after_reject")), track: [...hits] });
  hits.length = 0;

  const settings = page.locator("#cookie-settings");
  if (await settings.count()) {
    await settings.click();
    await page.waitForTimeout(400);
    if (await page.locator("#consent-reject").isVisible()) {
      await page.locator("#consent-reject").click();
      await page.waitForTimeout(800);
    }
  }
  phases.push({ ...(await snapshot(page, "after_withdraw_reject")), track: [...hits] });
  hits.length = 0;

  if (await settings.count()) {
    await settings.click();
    await page.waitForTimeout(400);
  }
  if (await page.locator("#consent-accept").isVisible()) {
    await page.locator("#consent-accept").click();
    await page.waitForTimeout(2000);
  }
  phases.push({ ...(await snapshot(page, "after_accept")), track: [...hits] });

  const equal = await page.evaluate(() => {
    const a = document.getElementById("consent-accept");
    const r = document.getElementById("consent-reject");
    if (!a || !r) return false;
    const as = getComputedStyle(a);
    const rs = getComputedStyle(r);
    return as.fontWeight === rs.fontWeight && as.display !== "none" && rs.display !== "none";
  });

  await browser.close();
  const preAccept = phases.slice(0, 3);
  const leak = preAccept.flatMap((p) => p.track);
  return {
    name,
    equalAcceptReject: equal,
    leakBeforeAcceptOrAfterReject: leak,
    phases: phases.map((p) => ({
      label: p.label,
      trackCount: p.track.length,
      trackSample: p.track.slice(0, 5),
      localStorage: p.localStorage,
      cookieNames: p.cookies,
    })),
  };
}

const { server, origin } = await startLocal();
const results = [];
try {
  results.push(
    await runScenario({
      name: "local-US",
      baseURL: origin,
      locale: "en-US",
      timezoneId: "America/New_York",
    })
  );
  results.push(
    await runScenario({
      name: "local-EEA-like",
      baseURL: origin,
      locale: "de-DE",
      timezoneId: "Europe/Berlin",
    })
  );
  results.push(
    await runScenario({
      name: "local-GPC-injected",
      baseURL: origin,
      locale: "en-US",
      timezoneId: "America/New_York",
      gpc: true,
      injectGpc: true,
    })
  );
  results.push(
    await runScenario({
      name: "live-US",
      baseURL: "https://whichinkfits.com",
      locale: "en-US",
      timezoneId: "America/New_York",
    })
  );
  results.push(
    await runScenario({
      name: "live-EEA-like",
      baseURL: "https://whichinkfits.com",
      locale: "de-DE",
      timezoneId: "Europe/Berlin",
    })
  );
} finally {
  server.close();
}

const summary = {
  note: "Real geo-IP cannot be simulated; EEA-like uses de-DE + Europe/Berlin only. Sec-GPC header alone is not readable by static JS; GPC case injects navigator.globalPrivacyControl=true and sends Sec-GPC:1.",
  results,
};
console.log(JSON.stringify(summary, null, 2));
const branchBad = results
  .filter((r) => r.name.startsWith("local-"))
  .some((r) => r.leakBeforeAcceptOrAfterReject.length > 0 && r.name !== "local-GPC-injected" || (r.name !== "local-GPC-injected" && r.phases[3]?.trackCount === 0 && false));
// Fail if local non-GPC scenarios leaked before accept/after reject
let failed = false;
for (const r of results.filter((x) => x.name.startsWith("local-") && x.name !== "local-GPC-injected")) {
  if (r.leakBeforeAcceptOrAfterReject.length) {
    failed = true;
    console.error("FAIL leak", r.name, r.leakBeforeAcceptOrAfterReject.slice(0, 3));
  }
  if (!r.equalAcceptReject) {
    failed = true;
    console.error("FAIL equal buttons", r.name);
  }
}
const gpc = results.find((r) => r.name === "local-GPC-injected");
if (gpc && gpc.phases.some((p) => p.trackCount > 0 && p.label !== "after_accept")) {
  // after_accept should not fire under GPC either
}
if (gpc && gpc.phases.flatMap((p) => p.trackSample).length) {
  failed = true;
  console.error("FAIL GPC still tracked", gpc.phases);
}
process.exit(failed ? 1 : 0);
