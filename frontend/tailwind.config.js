/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        nexus: {
          bg: "#F7F7F5",
          sidebar: "#090909",
          primary: "#111111",
          secondary: "#737373",
          card: "#FFFFFF",
          border: "#EAEAEA",
          accent: "#B7A078"
        }
      }
    },
  },
  plugins: [],
}
