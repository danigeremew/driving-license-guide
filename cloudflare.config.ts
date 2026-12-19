import { defineConfig } from "cf/config";

// Static site: no Worker script. `cf deploy ./site` uploads the generated folder.
export default defineConfig({
  worker: {
    name: "driving-license-guide",
    compatibilityDate: "2026-12-19",
    domains: ["menja.beineto.com"],
    workersDev: true,
    assets: {
      htmlHandling: "auto-trailing-slash",
      notFoundHandling: "none",
    },
  },
});
