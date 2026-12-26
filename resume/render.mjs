// Render resume.html to a one-page Letter PDF with Playwright.
// Usage: node resume/render.mjs <input.html> <output.pdf>
// Playwright is resolved from PLAYWRIGHT_FROM (a folder with node_modules/playwright) or the cwd.
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import path from "node:path";
const require = createRequire(path.join(process.env.PLAYWRIGHT_FROM || process.cwd(), "noop.js"));
const { chromium } = require("playwright");
const [, , input, output] = process.argv;
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(pathToFileURL(path.resolve(input)).href, { waitUntil: "load" });
await page.pdf({ path: output, format: "Letter", printBackground: true, preferCSSPageSize: true });
const pages = await page.evaluate(() => Math.ceil(document.documentElement.scrollHeight / (11 * 96 - 0.9 * 96)));
await browser.close();
console.log(`wrote ${output} (estimated pages: ${pages})`);
