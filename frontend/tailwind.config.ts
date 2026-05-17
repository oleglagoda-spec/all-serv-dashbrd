import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: "#090B10",
        panel: "#111522",
        panelSoft: "#161B2C",
        line: "#27304a",
        textMain: "#E8EEFF",
        textDim: "#9AA5C3",
        accent: "#47D1A8",
        youtube: "#ff4545",
        tiktok: "#4ac6ff",
        instagram: "#ffb14a",
      },
      boxShadow: {
        panel: "0 10px 30px rgba(0,0,0,0.35)",
      },
      borderRadius: {
        xl2: "1rem",
      },
    },
  },
  plugins: [],
};

export default config;
