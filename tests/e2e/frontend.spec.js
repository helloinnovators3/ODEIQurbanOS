const { test, expect } = require("@playwright/test");

test.beforeEach(async ({ page }) => {
  await page.goto("/");
});

test("primary navigation, deep links and Back/Forward share one route lifecycle", async ({ page }) => {
  await page.getByRole("button", { name: "Markets" }).click();
  await expect(page.getByRole("heading", { name: "Markets", level: 1 })).toBeVisible();
  await expect(page).toHaveURL(/#page=Markets$/);

  await page.goBack();
  await expect(page.getByRole("heading", { name: "Good morning", level: 1 })).toBeVisible();
  await page.goForward();
  await expect(page.getByRole("heading", { name: "Markets", level: 1 })).toBeVisible();
});

test("overview actions and module-card drill-downs use the shared router", async ({ page }) => {
  await page.getByRole("button", { name: "View reports" }).click();
  await expect(page.getByRole("heading", { name: "Reports", level: 1 })).toBeVisible();
  await expect(page).toHaveURL(/#page=Reports$/);

  await page.goto("/");
  await page.locator('[data-module="OQ-09"]').click();
  await expect(page.getByRole("heading", { name: "AI Quant Engine", level: 1 })).toBeVisible();
  await expect(page).toHaveURL(/#page=AI%20Quant%20Engine$/);
});

test("all 24 module cards open their corresponding drill-down screens", async ({ page }) => {
  const modules = [
    ["OQ-01", "Quant Core"],
    ["OQ-02", "Identity & Access"],
    ["OQ-03", "Quant Administration"],
    ["OQ-04", "Compliance & Governance"],
    ["OQ-05", "Market Data Engine"],
    ["OQ-06", "Market Intelligence"],
    ["OQ-07", "Technical Analysis"],
    ["OQ-08", "Quant Research Lab"],
    ["OQ-09", "AI Quant Engine"],
    ["OQ-10", "Strategy Studio"],
    ["OQ-11", "Algorithmic Trading Engine"],
    ["OQ-12", "Arbitrage Engine"],
    ["OQ-13", "Backtesting Engine"],
    ["OQ-14", "Paper Trading"],
    ["OQ-15", "Order Management System"],
    ["OQ-16", "Exchange & Broker Gateway"],
    ["OQ-17", "Portfolio Management"],
    ["OQ-18", "Risk Management Engine"],
    ["OQ-19", "Quant Ledger"],
    ["OQ-20", "Treasury & Settlement"],
    ["OQ-21", "Strategy Marketplace"],
    ["OQ-22", "Developer Platform"],
    ["OQ-23", "Subscription & Billing"],
    ["OQ-24", "Institutional & White Label"],
  ];

  for (const [id, name] of modules) {
    await page.locator(`[data-module="${id}"]`).click();
    await expect(page.getByRole("heading", { name, level: 1 })).toBeVisible();
    expect(await page.evaluate(() => location.hash)).toBe(`#page=${encodeURIComponent(name)}`);
    await page.goBack();
    await expect(page.getByRole("heading", { name: "Good morning", level: 1 })).toBeVisible();
  }
});

test("all module screens remain within narrow mobile viewport and common breakpoints", async ({ page }) => {
  const modules = [
    ["OQ-01", "Quant Core"], ["OQ-02", "Identity & Access"],
    ["OQ-03", "Quant Administration"], ["OQ-04", "Compliance & Governance"],
    ["OQ-05", "Market Data Engine"], ["OQ-06", "Market Intelligence"],
    ["OQ-07", "Technical Analysis"], ["OQ-08", "Quant Research Lab"],
    ["OQ-09", "AI Quant Engine"], ["OQ-10", "Strategy Studio"],
    ["OQ-11", "Algorithmic Trading Engine"], ["OQ-12", "Arbitrage Engine"],
    ["OQ-13", "Backtesting Engine"], ["OQ-14", "Paper Trading"],
    ["OQ-15", "Order Management System"], ["OQ-16", "Exchange & Broker Gateway"],
    ["OQ-17", "Portfolio Management"], ["OQ-18", "Risk Management Engine"],
    ["OQ-19", "Quant Ledger"], ["OQ-20", "Treasury & Settlement"],
    ["OQ-21", "Strategy Marketplace"], ["OQ-22", "Developer Platform"],
    ["OQ-23", "Subscription & Billing"], ["OQ-24", "Institutional & White Label"],
  ];

  await page.setViewportSize({ width: 320, height: 800 });
  for (const [id, name] of modules) {
    await page.locator(`[data-module="${id}"]`).click();
    await expect(page.getByRole("heading", { name, level: 1 })).toBeVisible();
    const mobileWidth = await page.evaluate(() => ({
      viewport: document.documentElement.clientWidth,
      document: document.documentElement.scrollWidth,
    }));
    expect(mobileWidth.document, `${id} overflows at 320px`).toBeLessThanOrEqual(mobileWidth.viewport + 1);
    await page.goBack();
    await expect(page.getByRole("heading", { name: "Good morning", level: 1 })).toBeVisible();
  }

  for (const width of [390, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    const dimensions = await page.evaluate(() => ({
      viewport: document.documentElement.clientWidth,
      document: document.documentElement.scrollWidth,
    }));
    expect(dimensions.document, `Overview overflows at ${width}px`).toBeLessThanOrEqual(dimensions.viewport + 1);
  }
});

test("global search opens a module and preserves route history", async ({ page }) => {
  const search = page.getByRole("combobox", { name: "Search all 24 modules" });
  await search.fill("OQ-09");
  await page.getByRole("option", { name: /OQ-09 AI Quant Engine/ }).click();
  await expect(page.getByRole("heading", { name: "AI Quant Engine", level: 1 })).toBeVisible();
  await expect(page).toHaveURL(/#page=AI%20Quant%20Engine$/);
});

test("workspace selector changes perspective without implying authorization", async ({ page }) => {
  await page.locator("#workspaceSelect").selectOption("Quant Research");
  await expect(page.getByRole("heading", { name: "Research Lab", level: 1 })).toBeVisible();
  await expect(page.locator("#workspaceSelect")).toHaveValue("Quant Research");
  await expect(page).toHaveURL(/#page=Research%20Lab$/);
});

test("display preferences persist across reload without storing sensitive data", async ({ page }) => {
  await page.getByRole("button", { name: "Settings" }).click();
  await page.getByLabel("Color theme").selectOption("light");
  await page.getByLabel("Default workspace perspective").selectOption("Institutional");
  await page.getByLabel("Compact information density").check();
  await page.getByLabel("Reduce interface motion").check();

  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expect(page.locator("html")).toHaveAttribute("data-density", "compact");
  await expect(page.locator("html")).toHaveAttribute("data-motion", "reduced");
  await expect(page.locator("#workspaceSelect")).toHaveValue("Institutional");

  const stored = await page.evaluate(() => Object.keys(localStorage));
  expect(stored.every((key) => key.startsWith("odeiqurbanos.ui."))).toBeTruthy();
  expect(stored.some((key) => /password|token|secret|account|financial/i.test(key))).toBeFalsy();

  await page.evaluate(() => history.replaceState({}, "", location.pathname + location.search));
  await page.reload();
  await expect(page.getByRole("heading", { name: "Institutional", level: 1 })).toBeVisible();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expect(page.locator("html")).toHaveAttribute("data-density", "compact");
  await expect(page.locator("html")).toHaveAttribute("data-motion", "reduced");
  await page.getByRole("button", { name: "Settings" }).click();
  await expect(page.getByLabel("Color theme")).toHaveValue("light");
  await expect(page.getByLabel("Default workspace perspective")).toHaveValue("Institutional");
  await expect(page.getByLabel("Compact information density")).toBeChecked();
  await expect(page.getByLabel("Reduce interface motion")).toBeChecked();
});

test("saved workspace opens on a clean start while explicit deep links take precedence", async ({ page }) => {
  await page.locator("#workspaceSelect").selectOption("Quant Research");
  await page.evaluate(() => history.replaceState({}, "", location.pathname + location.search));
  await page.reload();
  await expect(page.getByRole("heading", { name: "Research Lab", level: 1 })).toBeVisible();

  await page.goto("/#page=Markets");
  await expect(page.getByRole("heading", { name: "Markets", level: 1 })).toBeVisible();
});

test("unknown initial deep links normalize to Overview", async ({ page }) => {
  await page.goto("/#page=NotARealModule");
  await expect(page.getByRole("heading", { name: "Good morning", level: 1 })).toBeVisible();
  await expect(page).not.toHaveURL(/#page=/);
});

test("unknown browser-history routes recover to Overview", async ({ page }) => {
  await page.getByRole("button", { name: "Markets" }).click();
  await page.evaluate(() => history.pushState({ page: "invalid" }, "", "#page=NotARealModule"));
  await page.goBack();
  await page.goForward();
  await expect(page.getByRole("heading", { name: "Good morning", level: 1 })).toBeVisible();
  await expect(page).not.toHaveURL(/#page=/);
});

test("mobile navigation traps focus, dismisses with Escape and restores focus", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  const trigger = page.getByRole("button", { name: "Open navigation" });
  const close = page.locator("#closeMenuBtn");
  await trigger.click();
  await expect(page.getByRole("button", { name: "Close navigation" })).toHaveCount(1);
  await expect(close).toBeFocused();
  await page.keyboard.press("Shift+Tab");
  await expect(page.getByRole("button", { name: "Settings" })).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(close).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(page.locator("#sidebar")).not.toHaveClass(/open/);
  await expect(trigger).toBeFocused();
});

test("MAC demo-data lifecycle remains disabled without authorized backend", async ({ page }) => {
  await page.getByRole("button", { name: "MAC Console" }).click();
  for (const action of ["Turn ON", "Turn OFF", "Hide", "Show", "Seed", "Reset", "Remove"]) {
    await expect(page.getByRole("button", { name: action })).toBeDisabled();
  }
});
