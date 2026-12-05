import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import fs from "node:fs";
import { fileURLToPath } from "node:url";

const story = fileURLToPath(new URL("./public/story.html", import.meta.url));

// "/" is the guided git tutorial (story.html) when it is mounted by docker-compose.
// The React demo app lives at "/app".
const routes = () => ({
  name: "git-story-routes",
  configureServer(server) {
    server.middlewares.use((req, _res, next) => {
      const [path, qs = ""] = req.url.split("?");
      const q = qs ? "?" + qs : "";
      if (path === "/app" || path === "/app/") req.url = "/index.html" + q;
      else if (path === "/" && fs.existsSync(story)) req.url = "/story.html" + q;
      next();
    });
  },
});

export default defineConfig({ plugins: [react(), routes()] });
