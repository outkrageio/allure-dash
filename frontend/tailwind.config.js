/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Allure-inspired colors
        'allure': {
          'passed': '#97cc64',
          'failed': '#fd5a3e',
          'broken': '#ffd050',
          'skipped': '#aaa',
          'unknown': '#d35ebe',
        }
      }
    },
  },
  plugins: [],
}
