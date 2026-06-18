export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "Satoshi", "ui-sans-serif", "system-ui"],
      },
      colors: {
        obsidian: "#090a0f",
        slate: {
          50: "#f8f9fa",
          100: "#f1f3f5",
          200: "#e9ecef",
          300: "#dee2e6",
          400: "#ced4da",
          500: "#adb5bd",
          600: "#868e96",
          700: "#495057",
          800: "#343a40",
          900: "#212529",
          950: "#12131a",
        },
        card: {
          bg: "#13141c",
          border: "rgba(255,255,255,0.055)",
          hover: "rgba(255,255,255,0.08)",
        },
        accent: {
          indigo: "#6366f1",
          violet: "#8b5cf6",
          emerald: "#10b981",
          rose: "#f43f5e",
          sky: "#0ea5e9",
        },
        ink: "#090a0f",
        glass: "rgba(255,255,255,0.03)",
        line: "rgba(255,255,255,0.06)",
      },
      boxShadow: {
        premium: "0 1px 2px rgba(0,0,0,0.3), 0 16px 48px rgba(0,0,0,0.6)",
        subtle: "0 4px 20px rgba(0,0,0,0.25)",
        btn: "0 1px 2px rgba(0,0,0,0.1), 0 4px 12px rgba(99,102,241,0.15)",
      },
      backgroundImage: {
        "radial-cinema": "radial-gradient(circle at 50% 0%, rgba(99,102,241,0.06), transparent 50%), linear-gradient(180deg, #090a0f 0%, #0d0e14 100%)",
        "prism-surface": "linear-gradient(180deg, #090a0f 0%, #0c0d12 46%, #090a0f 100%)",
      },
    },
  },
  plugins: [],
};
