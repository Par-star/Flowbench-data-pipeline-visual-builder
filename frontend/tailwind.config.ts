import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#0B0D10",
        panel: "#12151A",
        panel2: "#171B21",
        line: "#242A32",
        amber: "#F0A93A",
        cyan: "#3FD5C8",
        violet: "#9C8CF0",
      },
      fontFamily: {
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
  plugins: [],
};
export default config;
