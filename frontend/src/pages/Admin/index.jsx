import React, { useEffect, useState } from 'react';
import { adminAPI } from '../../services/api';
import toast from 'react-hot-toast';
import { Users, FileText, BrainCircuit, Map, ShieldCheck, ShieldOff } from 'lucide-react';
import { clsx } from 'clsx';

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([adminAPI.getStats(), adminAPI.getUsers({ page: 1, limit: 20 })])
      .then(([sRes, uRes]) => { setStats(sRes.data); setUsers(uRes.data.users); })
      .catch(() => toast.error('Failed to load admin data'))
      .finally(() => setLoading(false));
  }, []);

  const handleToggle = async (userId, isActive) => {
    try {
      isActive ? await adminAPI.deactivateUser(userId) : await adminAPI.activateUser(userId);
      setUsers(users.map(u => u.id === userId ? { ...u, is_active: !isActive } : u));
      toast.success(`User ${isActive ? 'deactivated' : 'activated'}`);
    } catch { toast.error('Action failed'); }
  };

  return (
    <div className="animate-fade-in max-w-6xl">
      <div className="mb-8">
        <h1 className="page-title">Admin Dashboard</h1>
        <p className="text-slate-500 mt-1 text-sm">Platform statistics and user management.</p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Total Users', value: stats?.total_users || 0, icon: Users, color: 'bg-blue-50 text-blue-600' },
          { label: 'Active Users', value: stats?.active_users || 0, icon: ShieldCheck, color: 'bg-green-50 text-green-600' },
          { label: 'Resumes Parsed', value: stats?.total_resumes || 0, icon: FileText, color: 'bg-purple-50 text-purple-600' },
          { label: 'AI Analyses', value: stats?.total_ai_calls || 0, icon: BrainCircuit, color: 'bg-amber-50 text-amber-600' },
        ].map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="card p-6">
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center mb-4 ${color}`}><Icon size={20} /></div>
            <div className="text-3xl font-bold text-slate-900">{value}</div>
            <div className="text-sm text-slate-500 mt-1">{label}</div>
          </div>
        ))}
      </div>

      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100">
          <h2 className="font-semibold text-slate-900">User Management</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                {['#', 'Email', 'Name', 'Role', 'Status', 'Joined', 'Action'].map(h => (
                  <th key={h} className="px-6 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wide">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map(u => (
                <tr key={u.id} className="hover:bg-slate-50 transition-colors">
                  <td className="px-6 py-4 text-slate-400 font-mono">{u.id}</td>
                  <td className="px-6 py-4 font-medium text-slate-900">{u.email}</td>
                  <td className="px-6 py-4 text-slate-600">{u.name || '—'}</td>
                  <td className="px-6 py-4">
                    <span className={clsx('badge', u.role === 'admin' ? 'badge-purple' : 'badge-slate')}>{u.role}</span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={clsx('badge', u.is_active ? 'badge-green' : 'badge-red')}>
                      {u.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-slate-400">{new Date(u.created_at).toLocaleDateString()}</td>
                  <td className="px-6 py-4">
                    <button onClick={() => handleToggle(u.id, u.is_active)} disabled={u.role === 'admin'}
                      className={clsx('btn text-xs py-1 px-3', u.is_active ? 'btn-secondary hover:text-red-600' : 'btn-secondary hover:text-green-600')}>
                      {u.is_active ? <ShieldOff size={12} /> : <ShieldCheck size={12} />}
                      {u.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {users.length === 0 && !loading && (
            <div className="py-12 text-center text-slate-400 text-sm">No users found.</div>
          )}
        </div>
      </div>
    </div>
  );
}
