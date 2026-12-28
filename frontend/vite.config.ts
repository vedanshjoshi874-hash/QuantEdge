import { defineConfig } from "vite";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";

export default defineConfig(({ mode, command }) => {
  const local = command === "serve" && mode === "localdata";
  return {
    base: "./",
    server: { host: "127.0.0.1", cors: false, fs: { strict: true } },
    define: { __PRIVATE__: JSON.stringify(local) },
    plugins: local
      ? [
          {
            name: "loopback-history",
            apply: "serve",
            configureServer(server) {
              server.middlewares.use("/local", async (req, res) => {
                const path = req.url ?? "";
                if (
                  req.method !== "GET" ||
                  req.socket.remoteAddress !== "127.0.0.1" ||
                  !/^\/(development|validation|retrospective)-(?:V1|[ABCD]\d{2})\.json$/.test(
                    path,
                  ) ||
                  !/^127\.0\.0\.1:\d+$/.test(req.headers.host ?? "") ||
                  (req.headers.origin &&
                    req.headers.origin !== "http://" + req.headers.host)
                ) {
                  res.statusCode = 403;
                  res.end();
                  return;
                }
                try {
                  const bytes = await readFile(
                    fileURLToPath(
                      new URL("../v2/private" + path, import.meta.url),
                    ),
                  );
                  res.setHeader("Content-Type", "application/json");
                  res.setHeader("Cache-Control", "private, no-store");
                  res.end(bytes);
                } catch {
                  res.statusCode = 404;
                  res.end();
                }
              });
            },
          },
        ]
      : [],
  };
});
