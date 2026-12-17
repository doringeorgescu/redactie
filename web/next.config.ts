import type { NextConfig } from "next";

// Fără cacheComponents: folosim `export const revalidate` din plan (CLAUDE.md §9, Faza 13).
const nextConfig: NextConfig = {
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
