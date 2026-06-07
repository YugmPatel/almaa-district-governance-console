/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#17221f",
        canvas: "#f5f7f4",
        forest: {
          50: "#eef8f2",
          100: "#d8eee0",
          500: "#2f7d58",
          600: "#246748",
          700: "#1d523b",
          900: "#173c2e"
        },
        gold: "#d9a441"
      },
      boxShadow: {
        panel: "0 1px 2px rgba(23,34,31,.04), 0 8px 28px rgba(23,34,31,.05)"
      }
    }
  },
  plugins: []
};

