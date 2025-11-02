/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#10b981',
          dark: '#059669',
          light: '#34d399'
        },
        warning: {
          DEFAULT: '#f59e0b',
          dark: '#d97706',
          light: '#fbbf24'
        },
        danger: {
          DEFAULT: '#ef4444',
          dark: '#dc2626',
          light: '#f87171'
        },
        water: {
          DEFAULT: '#3b82f6',
          dark: '#2563eb',
          light: '#60a5fa'
        },
        neutral: {
          DEFAULT: '#6b7280',
          dark: '#4b5563',
          light: '#9ca3af'
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        arabic: ['Tajawal', 'Cairo', 'sans-serif']
      },
      fontSize: {
        'heading-xl': ['28px', { lineHeight: '1.2', fontWeight: '700' }],
        'heading-lg': ['24px', { lineHeight: '1.3', fontWeight: '600' }],
        'body-xl': ['20px', { lineHeight: '1.5', fontWeight: '500' }],
        'body': ['18px', { lineHeight: '1.6', fontWeight: '400' }],
        'caption': ['16px', { lineHeight: '1.5', fontWeight: '400' }]
      },
      minHeight: {
        'touch': '48px'
      },
      minWidth: {
        'touch': '48px'
      }
    },
  },
  plugins: [],
}
