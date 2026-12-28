const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const r = require("./public/research.json");
const money = (n) =>
  "₹" +
  n.toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
const pct = (n) => (n > 0 ? "+" : "") + (n * 100).toFixed(2) + "%";
async function check(browser, port, width) {
  const p = await browser.newPage({ viewport: { width, height: 930 } });
  const local = port === 5217,
    errors = [];
  p.setDefaultTimeout(16000);
  p.on("pageerror", (e) => errors.push(e.message));
  p.on("request", (req) => {
    if (!local && req.url().includes("/local/")) errors.push(req.url());
  });
  await p.goto("http://127.0.0.1:" + port);
  const strategy = p.getByLabel("Strategy", { exact: true }),
    period = p.getByLabel("Window");
  await strategy.waitFor();
  assert.equal(await strategy.inputValue(), "V1");
  for (const dark of [false, true]) {
    if (dark) await p.getByLabel("Toggle theme").click();
    assert.equal(
      await p.locator("main").evaluate((x) => x.classList.contains("dark")),
      dark,
    );
    for (const tab of [
      "Terminal",
      "Portfolio",
      "Strategy Lab",
      "Research",
      "Settings",
    ]) {
      await p.getByRole("button", { name: tab, exact: true }).click();
      if (tab === "Terminal") {
        if (local) {
          await p.waitForSelector("canvas");
          await p.getByText("End", { exact: true }).click();
          await p.locator(".stock").first().click();
          await p.getByLabel("Previous session").click();
          await p.getByText("3M", { exact: true }).click();
          await p.locator(".canvas").click();
          await p.mouse.move(1, 1);
          await p.waitForTimeout(200);
          const session = await p
            .locator('[aria-label="Session"] option:checked')
            .textContent();
          const expected = new Date(session + "T00:00:00").toLocaleDateString(
            "en-GB",
            { day: "2-digit", month: "short", year: "numeric" },
          );
          assert.equal(
            await p.locator(".ohlc span").first().innerText(),
            expected,
          );
          await p.getByText(/Signals ·/).click();
          assert.equal(
            await p.locator("tbody td").first().innerText(),
            session,
          );
          await p.getByText("Last buy signal").click();
        } else await p.getByText(/require private local history/).waitFor();
      }
      if (tab === "Portfolio") {
        await p.waitForSelector("canvas");
        for (const id of dark
          ? ["V1"]
          : ["V1", ...Object.values(r.lock.families), "V1"]) {
          await strategy.selectOption(id);
          for (const window of ["validation", "retrospective", "development"]) {
            await period.selectOption(window);
            const m = r.experiments.find(
              (x) => x.id === id && x.window === window,
            );
            if (local) await p.locator("summary").waitFor();
            await p
              .getByText(money(100000 * (1 + m.net)), { exact: true })
              .first()
              .waitFor();
            const values = await p.locator(".metrics b").allTextContents();
            assert.deepEqual(values.slice(1), [
              pct(m.net),
              pct(m.nifty),
              pct(m.basket),
              pct(m.dd),
              m.sharpe.toFixed(2),
              String(m.trades),
            ]);
          }
        }
      }
      if (tab === "Strategy Lab") {
        const rows = p.getByTestId("experiments").locator("tbody tr");
        for (const window of ["validation", "retrospective", "development"]) {
          await period.selectOption(window);
          const cells = await rows.evaluateAll((rs) =>
            rs.map((tr) => Array.from(tr.cells, (c) => c.textContent)),
          );
          assert.equal(cells.length, 52);
          const source = [
            ...r.experiments.filter(
              (x) => x.window === window && x.id !== "V1",
            ),
            ...r.portfolio[window].filter((x) => x.id.startsWith("P")),
          ];
          for (const [i, x] of source.entries()) {
            assert(cells[i][0].startsWith(x.id + " "));
            assert.equal(cells[i][1], pct(x.net));
            assert.equal(cells[i][5], pct(x.dd));
          }
        }
        await p.getByLabel("Experiment family").selectOption("P");
        assert.equal(await rows.count(), 22);
      }
      if (tab === "Research")
        await p.getByText(/17 of 18 core-satellite/).waitFor();
      if (tab === "Settings")
        await p
          .getByText(dark ? "Switch to light mode" : "Switch to dark mode")
          .waitFor();
      assert.equal(
        await p.evaluate(
          () => document.documentElement.scrollWidth - innerWidth,
        ),
        0,
        tab,
      );
    }
    assert.deepEqual(errors, []);
    console.log(port, width, dark ? "dark" : "light", "five workspaces passed");
  }
  await p.close();
}
async function run() {
  const b = await chromium.launch({
    executablePath: process.env.CHROME,
    headless: true,
    args: ["--disable-dev-shm-usage"],
  });
  try {
    for (const port of [4217, 5217])
      for (const width of [1440, 390]) await check(b, port, width);
  } finally {
    await b.close();
  }
}
run().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
