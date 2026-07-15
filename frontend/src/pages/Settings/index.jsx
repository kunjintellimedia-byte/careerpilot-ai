import React from 'react';
import { useAuthStore } from '../../store/authStore';
import { useNavigate } from 'react-router-dom';
import { User, Bell, Shield, LogOut, Trash2 } from 'lucide-react';

const Section = ({ title, icon: Icon, children }) => (
  <div className="card p-6">
    <div className="flex items-center gap-2 mb-5 pb-4 border-b border-slate-100">
      <div className="w-8 h-8 rounded-lg bg-slate-100 flex items-center justify-center">
        <Icon size={16} className="text-slate-600" />
      </div>
      <h2 className="font-semibold text-slate-900">{title}</h2>
    </div>
    {children}
  </div>
);

const Row = ({ label, desc, action }) => (
  <div className="flex items-center justify-between py-3 border-b border-slate-100 last:border-0">
    <div>
      <div className="text-sm font-medium text-slate-900">{label}</div>
      {desc && <div className="text-xs text-slate-400 mt-0.5">{desc}</div>}
    </div>
    {action}
  </div>
);

export default function Settings() {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => { logout(); navigate('/login'); };

  return (
    <div className="animate-fade-in max-w-3xl">
      <div className="mb-8">
        <h1 className="page-title">Settings</h1>
        <p className="text-slate-500 mt-1 text-sm">Manage your account and preferences.</p>
      </div>

      <div className="space-y-6">
        <Section title="Account" icon={User}>
          <Row label="Email Address" desc={user?.email} action={
            <button className="btn-secondary text-xs">Change</button>
          } />
          <Row label="Password" desc="Update your login password" action={
            <button className="btn-secondary text-xs">Update</button>
          } />
          <Row label="Account Role" desc={user?.role} />
        </Section>

        <Section title="Notifications" icon={Bell}>
          <Row label="Email Notifications" desc="Receive weekly career insights" action={
            <label className="relative inline-flex cursor-pointer items-center">
              <input type="checkbox" defaultChecked className="peer sr-only" />
              <div className="peer h-5 w-9 rounded-full bg-slate-200 after:absolute after:left-0.5 after:top-0.5 after:h-4 after:w-4 after:rounded-full after:bg-white after:transition-all after:content-[''] peer-checked:bg-primary-600 peer-checked:after:translate-x-4" />
            </label>
          } />
        </Section>

        <Section title="Danger Zone" icon={Shield}>
          <Row label="Sign Out" desc="Sign out of your current session" action={
            <button onClick={handleLogout} className="btn text-xs py-1.5 px-3 text-red-600 border border-red-200 bg-red-50 hover:bg-red-100 rounded-xl">
              <LogOut size={12} /> Logout
            </button>
          } />
          <Row label="Delete Account" desc="Permanently remove your account and all data" action={
            <button className="btn text-xs py-1.5 px-3 text-red-600 border border-red-200 bg-red-50 hover:bg-red-100 rounded-xl">
              <Trash2 size={12} /> Delete
            </button>
          } />
        </Section>
      </div>
    </div>
  );
}
