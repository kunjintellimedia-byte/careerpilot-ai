import { createTheme, alpha } from '@mui/material/styles';

// Color tokens
export const colors = {
  darkBg: '#050B18',
  darkBg2: '#080F1F',
  darkCard: 'rgba(255, 255, 255, 0.03)',
  glassBorder: 'rgba(255, 255, 255, 0.08)',
  blue: {
    50: '#eff6ff',
    400: '#60a5fa',
    500: '#3b82f6',
    600: '#1E40AF',
    700: '#1d4ed8',
  },
  purple: {
    400: '#a78bfa',
    500: '#8b5cf6',
    600: '#7C3AED',
    700: '#6d28d9',
  },
  cyan: {
    400: '#22d3ee',
    500: '#06b6d4',
    accent: '#00D9FF',
  },
  gradient: {
    primary: 'linear-gradient(135deg, #1E40AF 0%, #7C3AED 50%, #00D9FF 100%)',
    card: 'linear-gradient(135deg, rgba(30,64,175,0.15) 0%, rgba(124,58,237,0.10) 100%)',
    hero: 'linear-gradient(135deg, #050B18 0%, #0D1B3E 50%, #120828 100%)',
    glow: 'radial-gradient(ellipse at top, rgba(124,58,237,0.3) 0%, transparent 70%)',
  }
};

const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: colors.blue[500], light: colors.blue[400], dark: colors.blue[600] },
    secondary: { main: colors.purple[600], light: colors.purple[400], dark: colors.purple[700] },
    info: { main: colors.cyan[500] },
    background: { default: colors.darkBg, paper: colors.darkCard },
    text: { primary: '#F8FAFC', secondary: 'rgba(248,250,252,0.6)' },
    divider: colors.glassBorder,
  },
  typography: {
    fontFamily: '"Inter", "Space Grotesk", -apple-system, sans-serif',
    h1: { fontFamily: '"Space Grotesk", sans-serif', fontWeight: 700 },
    h2: { fontFamily: '"Space Grotesk", sans-serif', fontWeight: 700 },
    h3: { fontFamily: '"Space Grotesk", sans-serif', fontWeight: 600 },
    h4: { fontFamily: '"Space Grotesk", sans-serif', fontWeight: 600 },
    h5: { fontFamily: '"Space Grotesk", sans-serif', fontWeight: 600 },
    h6: { fontWeight: 600 },
    button: { fontWeight: 600, letterSpacing: '0.02em' },
  },
  shape: { borderRadius: 12 },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          textTransform: 'none',
          fontWeight: 600,
          padding: '10px 24px',
        },
        containedPrimary: {
          background: 'linear-gradient(135deg, #1E40AF, #7C3AED)',
          boxShadow: '0 4px 20px rgba(124, 58, 237, 0.4)',
          '&:hover': {
            background: 'linear-gradient(135deg, #1d4ed8, #6d28d9)',
            boxShadow: '0 6px 28px rgba(124, 58, 237, 0.5)',
            transform: 'translateY(-1px)',
          },
          transition: 'all 0.2s ease',
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          background: 'rgba(255, 255, 255, 0.03)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(255, 255, 255, 0.08)',
          borderRadius: 16,
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          background: 'rgba(255, 255, 255, 0.03)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(255, 255, 255, 0.08)',
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            background: 'rgba(255, 255, 255, 0.04)',
            borderRadius: 10,
            '& fieldset': { borderColor: 'rgba(255, 255, 255, 0.12)' },
            '&:hover fieldset': { borderColor: 'rgba(255, 255, 255, 0.25)' },
            '&.Mui-focused fieldset': { borderColor: '#7C3AED' },
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          fontWeight: 500,
        },
      },
    },
    MuiLinearProgress: {
      styleOverrides: {
        root: {
          borderRadius: 999,
          height: 8,
          background: 'rgba(255,255,255,0.1)',
        },
        bar: {
          borderRadius: 999,
          background: 'linear-gradient(90deg, #1E40AF, #7C3AED)',
        },
      },
    },
  },
});

export default theme;
