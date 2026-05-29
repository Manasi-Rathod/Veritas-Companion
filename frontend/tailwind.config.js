export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        veritas: {
          ink: "#17221f",
          green: "#0f766e",
          deep: "#0b534b",
          soft: "#e9f7f3",
          parchment: "#f7f3ea",
        },
      },
      boxShadow: {
        soft: "0 20px 60px rgba(23,34,31,0.12)",
      },
    },
  },
  plugins: [],
};
