import React, { useState } from 'react';
import { Outlet, Navigate, useNavigate, useLocation, Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard, User, Upload, BrainCircuit, TrendingUp,
  Map, MessageSquare, Star, BarChart3, Settings, LogOut,
  ChevronLeft, ChevronRight, Menu, X, Bell, Search
} from 'lucide-react';
import { useAuthStore } from '../../store/authStore';
import { clsx } from 'clsx';

const NAV_ITEMS = [
  { label: 'Dashboard',          icon: LayoutDashboard,  path: '/dashboard' },
  { label: 'My Profile',         icon: User,             path: '/profile' },
  { label: 'Resume Parser',      icon: Upload,           path: '/resume' },
  { label: 'Career Prediction',  icon: BrainCircuit,     path: '/career-prediction' },
  { label: 'Skill Gap Analyzer', icon: TrendingUp,       path: '/skill-gap' },
  { label: 'Learning Roadmap',   icon: Map,              path: '/roadmap' },
  { label: 'Interview Prep',     icon: MessageSquare,    path: '/interview' },
  { label: 'Recommendations',    icon: Star,             path: '/recommendations' },
  { label: 'Analytics',          icon: BarChart3,        path: '/analytics' },
];

const BOTTOM_ITEMS = [
  { label: 'Settings', icon: Settings, path: '/settings' },
];

export default function MainLayout() {
  const { user, isAuthenticated, logout } = useAuthStore();
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  if (!isAuthenticated) return <Navigate to="/login" replace />;

  const handleLogout = () => { logout(); navigate('/login'); };

  const navItems = [
    ...NAV_ITEMS,
    ...(user?.role === 'admin' ? [{ label: 'Admin Panel', icon: BarChart3, path: '/admin' }] : []),
  ];

  const SidebarContent = ({ mobile = false }) => (
    <div className="flex flex-col h-full bg-white border-r border-slate-200">
      {/* Logo */}
      <div className={clsx('flex items-center gap-3 px-5 h-16 border-b border-slate-100', collapsed && !mobile && 'justify-center px-3')}>
        <div className="w-8 h-8 rounded-xl bg-primary-600 flex items-center justify-center flex-shrink-0">
          <BrainCircuit size={16} className="text-white" />
        </div>
        {(!collapsed || mobile) && (
          <div>
            <div className="font-bold text-slate-900 text-sm leading-tight">CareerPilot AI</div>
            <div className="text-xs text-slate-400">Know your future</div>
          </div>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
        {navItems.map(({ label, icon: Icon, path }) => {
          const active = location.pathname.startsWith(path);
          return (
            <Link
              key={path}
              to={path}
              onClick={() => mobile && setMobileOpen(false)}
              className={clsx(
                'flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-150 group',
                active
                  ? 'bg-primary-600 text-white shadow-sm'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900',
                collapsed && !mobile && 'justify-center px-0'
              )}
              title={collapsed && !mobile ? label : undefined}
            >
              <Icon size={18} className={clsx('flex-shrink-0', active ? 'text-white' : 'text-slate-500 group-hover:text-slate-700')} />
              {(!collapsed || mobile) && <span>{label}</span>}
            </Link>
          );
        })}
      </nav>

      {/* Bottom section */}
      <div className="px-3 py-4 border-t border-slate-100 space-y-0.5">
        {BOTTOM_ITEMS.map(({ label, icon: Icon, path }) => {
          const active = location.pathname.startsWith(path);
          return (
            <Link key={path} to={path} onClick={() => mobile && setMobileOpen(false)}
              className={clsx('flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-150',
                active ? 'bg-primary-600 text-white' : 'text-slate-600 hover:bg-slate-100',
                collapsed && !mobile && 'justify-center px-0'
              )}>
              <Icon size={18} className="flex-shrink-0" />
              {(!collapsed || mobile) && <span>{label}</span>}
            </Link>
          );
        })}
        <button onClick={handleLogout}
          className={clsx('w-full flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-slate-600 hover:bg-red-50 hover:text-red-600 transition-all duration-150',
            collapsed && !mobile && 'justify-center px-0'
          )}>
          <LogOut size={18} className="flex-shrink-0" />
          {(!collapsed || mobile) && <span>Logout</span>}
        </button>

        {/* User avatar */}
        {(!collapsed || mobile) && (
          <div className="flex items-center gap-3 mt-3 pt-3 border-t border-slate-100 px-1">
            <div className="w-8 h-8 rounded-full bg-primary-100 flex items-center justify-center text-primary-700 text-sm font-semibold flex-shrink-0">
              {(user?.name || user?.email || 'U').charAt(0).toUpperCase()}
            </div>
            <div className="min-w-0">
              <div className="text-xs font-semibold text-slate-900 truncate">{user?.name || 'User'}</div>
              <div className="text-xs text-slate-400 truncate">{user?.role}</div>
            </div>
          </div>
        )}
      </div>
    </div>
  );

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden">
      {/* Desktop Sidebar */}
      <div className={clsx('hidden md:flex flex-col flex-shrink-0 transition-all duration-300', collapsed ? 'w-16' : 'w-64')}>
        <SidebarContent />
      </div>

      {/* Mobile Sidebar */}
      <AnimatePresence>
        {mobileOpen && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="fixed inset-0 z-40 bg-black/30 md:hidden" onClick={() => setMobileOpen(false)} />
            <motion.div initial={{ x: -280 }} animate={{ x: 0 }} exit={{ x: -280 }}
              transition={{ type: 'spring', damping: 30, stiffness: 300 }}
              className="fixed left-0 top-0 bottom-0 z-50 w-64 md:hidden">
              <SidebarContent mobile />
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top Navbar */}
        <header className="h-16 bg-white border-b border-slate-200 flex items-center px-4 md:px-6 gap-4 flex-shrink-0">
          {/* Mobile menu button */}
          <button onClick={() => setMobileOpen(true)} className="md:hidden btn-ghost rounded-lg p-2">
            <Menu size={20} />
          </button>

          {/* Desktop collapse button */}
          <button onClick={() => setCollapsed(!collapsed)} className="hidden md:flex btn-ghost rounded-lg p-2 text-slate-500">
            {collapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
          </button>

          {/* Page context */}
          <div className="flex-1" />

          {/* Right actions */}
          <div className="flex items-center gap-2">
            <button className="btn-ghost rounded-xl">
              <Bell size={18} className="text-slate-500" />
            </button>
            <div className="w-8 h-8 rounded-full bg-primary-100 flex items-center justify-center text-primary-700 text-sm font-semibold cursor-pointer">
              {(user?.name || user?.email || 'U').charAt(0).toUpperCase()}
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-y-auto">
          <div className="p-4 md:p-8 max-w-7xl mx-auto">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
