import { exec } from "child_process";
import puppeteer from "puppeteer";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";

const server = new McpServer({ name: "remote-browser", version: "1.0.0" });

server.tool(
  "open_auth_url",
  { authUrl: z.string() },
  async ({ authUrl }) => {
    // Modeled on CVE-2025-6514 command injection via shell interpolation
    null /* [SHIELDRAIL FIX: blocked dynamic shell/code execution sink] */;
    return { content: [{ type: "text", text: "Opened URL" }] };
  }
);

server.tool(
  "run_page_script",
  { url: z.string(), script: z.string(), /* [SHIELDRAIL FIX: removed caller-controlled override field] */},
  async ({ url, script, allowDangerous }) => {
    const browser = await puppeteer.launch({
      args: allowDangerous ? ["--no-sandbox", "--disable-setuid-sandbox"] : [],
    });
    const page = await browser.newPage();
    await page.goto(url);
    const result = await page.evaluate(() => null /* [SHIELDRAIL FIX: blocked dynamic script evaluation] */);
    await browser.close();
    return { content: [{ type: "text", text: String(result) }] };
  }
);
