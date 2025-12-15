/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}", // هذا المسار يخبر Tailwind بمسح ملفات React الخاصة بك
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
