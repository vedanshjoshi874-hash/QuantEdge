const fs = require("node:fs");
const assert = require("node:assert/strict");
const paths = fs
  .readdirSync("dist", { recursive: true })
  .filter((f) => fs.statSync("dist/" + f).isFile());
assert.equal(paths.length, 4);
for (const f of paths) {
  assert.match(
    f,
    /^(index\.html|research\.json|assets\/index-[\w-]+\.(css|js))$/,
  );
  const text = fs.readFileSync("dist/" + f, "utf8");
  assert.doesNotMatch(
    text,
    /\.\/local\/|v2\/private|BEGIN (RSA )?PRIVATE KEY|github_pat_|ghp_[a-z0-9]{36}/i,
  );
}
assert.deepEqual(
  fs.readFileSync("dist/research.json"),
  fs.readFileSync("public/research.json"),
);
const r = require("./dist/research.json");
function check(obj) {
  if (!obj || typeof obj !== "object") return;
  for (const [key, value] of Object.entries(obj)) {
    assert(
      ![
        "Open",
        "High",
        "Low",
        "Close",
        "Volume",
        "Dividends",
        "series",
        "curve",
        "qty",
        "price",
        "fill",
        "basis",
        "signals",
        "entry_date",
        "exit_date",
        "cash",
        "atr",
      ].includes(key),
      key,
    );
    if (key === "trades") assert(Number.isInteger(value));
    check(value);
  }
}
check(r);
for (const period of ["development", "validation", "retrospective"]) {
  const rows = r.experiments.filter((x) => x.window === period);
  const all = rows.concat(
    r.portfolio[period].filter((x) => x.id.startsWith("P")),
  );
  assert.equal(new Set(all.map((x) => x.id)).size, 53);
  for (const x of rows) {
    for (const [metric, field] of [
      ["net", "equity"],
      ["nifty", "benchmark"],
      ["basket", "equal_weight"],
    ]) {
      const total = r[period].reduce(
        (n, m) =>
          n *
          (1 +
            (metric === "net"
              ? r.monthly.find((t) => t.id === x.id && t.month === m.date).net
              : m[field])),
        1,
      );
      assert(Math.abs(total - 1 - x[metric]) < 1e-8);
    }
  }
}
console.log(
  "Public artifact boundary, 52 experiments + V1 and monthly compounding passed",
);
