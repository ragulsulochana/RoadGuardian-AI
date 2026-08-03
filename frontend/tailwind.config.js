/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      colors: {
        bg: {
          primary: '#050816',
          secondary: '#0B1120',
          card: '#111827',
          elevated: '#162033',
        },
        glass: {
          DEFAULT: 'rgba(255,255,255,0.06)',
          border: 'rgba(255,255,255,0.08)',
          hover: 'rgba(255,255,255,0.10)',
        },
        brand: {
          purple: '#7C3AED',
          'purple-light': '#9D5CF6',
          'purple-dark': '#5B21B6',
          blue: '#3B82F6',
          'blue-light': '#60A5FA',
        },
        status: {
          success: '#22C55E',
          warning: '#F59E0B',
          danger: '#EF4444',
          info: '#06B6D4',
        },
        text: {
          primary: '#F8FAFC',
          secondary: '#94A3B8',
          muted: '#475569',
          disabled: '#334155',
        }
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'gradient-conic': 'conic-gradient(from 180deg at 50% 50%, var(--tw-gradient-stops))',
        'purple-glow': 'radial-gradient(circle at 50% 50%, rgba(124, 58, 237, 0.15), transparent 60%)',
        'blue-glow': 'radial-gradient(circle at 50% 50%, rgba(59, 130, 246, 0.12), transparent 60%)',
        'hero-gradient': 'linear-gradient(135deg, #050816 0%, #0B1120 50%, #0D0A1F 100%)',
      },
      boxShadow: {
        'card': '0 4px 24px -4px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.06)',
        'card-hover': '0 8px 40px -8px rgba(124, 58, 237, 0.3), 0 0 0 1px rgba(124, 58, 237, 0.2)',
        'glass': '0 0 0 1px rgba(255,255,255,0.08), 0 24px 48px -12px rgba(0,0,0,0.7)',
        'purple-glow': '0 0 40px -10px rgba(124, 58, 237, 0.5)',
        'blue-glow': '0 0 40px -10px rgba(59, 130, 246, 0.4)',
        'green-glow': '0 0 30px -8px rgba(34, 197, 94, 0.4)',
        'red-glow': '0 0 30px -8px rgba(239, 68, 68, 0.4)',
        'inner-glass': 'inset 0 1px 0 rgba(255,255,255,0.08)',
      },
      borderRadius: {
        'xl2': '20px',
        'xl3': '24px',
        'xl4': '28px',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'ping-slow': 'ping 2s cubic-bezier(0, 0, 0.2, 1) infinite',
        'float': 'float 6s ease-in-out infinite',
        'shimmer': 'shimmer 2s linear infinite',
        'gradient-x': 'gradient-x 4s ease infinite',
        'scan': 'scan 2s linear infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-10px)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        'gradient-x': {
          '0%, 100%': { backgroundPosition: '0% 50%' },
          '50%': { backgroundPosition: '100% 50%' },
        },
        scan: {
          '0%': { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100%)' },
        },
      },
    },
  },
  plugins: [],
}
