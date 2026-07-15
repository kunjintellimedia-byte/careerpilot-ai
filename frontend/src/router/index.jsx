import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from '../components/layout/MainLayout';
import { useAuthStore } from '../store/authStore';

// Pages
import LandingPage from '../pages/LandingPage';
import Login from '../pages/Auth/Login';
import Dashboard from '../pages/Dashboard';
import Profile from '../pages/Profile';
import ResumeUpload from '../pages/Resume';
import CareerPrediction from '../pages/CareerPrediction';
import SkillGap from '../pages/SkillGap';
import Roadmap from '../pages/Roadmap';
import InterviewPrep from '../pages/Interview';
import Recommendations from '../pages/Recommendations';
import Analytics from '../pages/Analytics';
import AdminDashboard from '../pages/Admin';
import Settings from '../pages/Settings';

export default function AppRouter() {
  const { user } = useAuthStore();

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<Login />} />
        
        {/* Protected Routes */}
        <Route element={<MainLayout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/resume" element={<ResumeUpload />} />
          <Route path="/career-prediction" element={<CareerPrediction />} />
          <Route path="/skill-gap" element={<SkillGap />} />
          <Route path="/roadmap" element={<Roadmap />} />
          <Route path="/interview" element={<InterviewPrep />} />
          <Route path="/recommendations" element={<Recommendations />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/settings" element={<Settings />} />
          
          {/* Admin only route */}
          {user?.role === 'admin' && (
            <Route path="/admin" element={<AdminDashboard />} />
          )}
        </Route>
        
        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
