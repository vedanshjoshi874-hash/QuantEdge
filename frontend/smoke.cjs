const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
async function run() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME,
    headless: true,
    args: ["--disable-dev-shm-usage"],
  });
  try {
    for (const port of [4217, 5217])
      for (const width of [1440, 390]) {
        const local = port === 5217;
        const p = await browser.newPage({ viewport: { width, height: 930 } });
        const errors = [];
        p.on("pageerror", (e) => errors.push(e.message));
        p.setDefaultTimeout(12000);
        await p.goto("http://127.0.0.1:" + port);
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
              await p.locator(".stock").first().click();
              await p.getByLabel("Previous session").click();
              await p.getByText("3M", { exact: true }).click();
              await p.getByText(/Signals ·/).click();
              await p.locator("tbody tr").first().waitFor();
            } else await p.getByText(/require private local history/).waitFor();
          }
          if (tab === "Portfolio") {
            await p.waitForSelector("canvas");
            for (const i of [1, 2, 0]) {
              await p.getByLabel("Window").selectOption({ index: i });
              await p
                .getByText(["₹1,20,901.46", "₹1,00,507.90", "₹97,700.92"][i], {
                  exact: true,
                })
                .first()
                .waitFor();
              if (local) await p.locator("summary").waitFor();
            }
          }
          if (tab === "Settings")
            await p.getByText("Switch to dark mode").click();
          assert.equal(
            await p.evaluate(
              () => document.documentElement.scrollWidth - innerWidth,
            ),
            0,
            tab,
          );
        }
        assert.deepEqual(errors, []);
        console.log(port, width, "five workspaces passed");
        await p.close();
      }
  } finally {
    await browser.close();
  }
}
run().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
