import { defineConfig } from "vite";
export default defineConfig({
  server: {
    proxy: {
      "^/(products|orders|auth|health|docs|redoc|openapi.json|static-offline-docs)":
        "http://127.0.0.1:8000",
    },
  },
});
