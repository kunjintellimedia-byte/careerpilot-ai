import React from 'react';
import { Toaster } from 'react-hot-toast';
import AppRouter from './router';

export default function App() {
  return (
    <>
      <Toaster
        position="top-right"
        toastOptions={{
          className: '',
          style: {
            borderRadius: '12px',
            background: '#fff',
            color: '#0f172a',
            border: '1px solid #e2e8f0',
            boxShadow: '0 4px 6px -1px rgba(0,0,0,0.07)',
            fontSize: '14px',
            fontFamily: 'Inter, sans-serif',
          },
          success: { iconTheme: { primary: '#16A34A', secondary: '#fff' } },
          error: { iconTheme: { primary: '#DC2626', secondary: '#fff' } },
        }}
      />
      <AppRouter />
    </>
  );
}
