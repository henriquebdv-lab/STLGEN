import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        studio: {
          ink: "#111827",
          paper: "#f7f7f5",
          accent: "#ff7043",
          muted: "#6b7280",
        },
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 24px 80px rgba(17, 24, 39, 0.10)",
      },
    },
  },
  plugins: [],
} satisfies Config;
