import React, { useEffect, useState } from 'react';
import { analyticsAPI } from '../../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Activity } from 'lucide-react';

const COLORS = ['#2563EB', '#7C3AED', '#06B6D4', '#16A34A', '#F59E0B', '#DC2626'];

export default function Analytics() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsAPI.getDashboard()
      .then(r => setData(r.data))
      .catch(() => setData({ total_analyses: 0, event_counts: {}, recent_activity: [] }))
      .finally(() => setLoading(false));
  }, []);

  const chartData = data?.event_counts
    ? Object.keys(data.event_counts).map(k => ({
        name: k.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
        value: data.event_counts[k],
      }))
    : [];

  return (
    <div className="animate-fade-in max-w-5xl">
      <div className="mb-8">
        <h1 className="page-title">Analytics</h1>
        <p className="text-slate-500 mt-1 text-sm">Track your platform usage and AI activity.</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
        <div className="card p-6 text-center">
          <div className="text-4xl font-bold text-primary-600 mb-1">{data?.total_analyses || 0}</div>
          <div className="text-sm text-slate-500">Total AI Analyses</div>
        </div>
        <div className="card p-6 text-center">
          <div className="text-4xl font-bold text-secondary-600 mb-1">{Object.keys(data?.event_counts || {}).length}</div>
          <div className="text-sm text-slate-500">Feature Types Used</div>
        </div>
        <div className="card p-6 text-center">
          <div className="text-4xl font-bold text-green-600 mb-1">{data?.recent_activity?.length || 0}</div>
          <div className="text-sm text-slate-500">Recent Events</div>
        </div>
      </div>

      {chartData.length > 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card p-6">
            <h3 className="font-semibold text-slate-900 mb-4">Usage by Feature</h3>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={chartData} margin={{ top: 0, right: 0, left: -20, bottom: 60 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} angle={-40} textAnchor="end" height={60} />
                <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip contentStyle={{ borderRadius: '12px', border: '1px solid #e2e8f0', boxShadow: '0 4px 6px rgba(0,0,0,0.05)' }} />
                <Bar dataKey="value" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="card p-6">
            <h3 className="font-semibold text-slate-900 mb-4">Usage Breakdown</h3>
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie data={chartData} cx="50%" cy="50%" innerRadius={70} outerRadius={110} paddingAngle={4} dataKey="value">
                  {chartData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ borderRadius: '12px', border: '1px solid #e2e8f0' }} />
              </PieChart>
            </ResponsiveContainer>
            <div className="flex flex-wrap gap-2 mt-2">
              {chartData.map((d, i) => (
                <div key={i} className="flex items-center gap-1.5">
                  <div className="w-2 h-2 rounded-full" style={{ background: COLORS[i % COLORS.length] }} />
                  <span className="text-xs text-slate-500">{d.name}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <div className="card p-16 flex flex-col items-center text-center">
          <div className="w-14 h-14 rounded-2xl bg-slate-100 flex items-center justify-center mb-4">
            <Activity size={24} className="text-slate-400" />
          </div>
          <p className="font-medium text-slate-700">No analytics data yet</p>
          <p className="text-sm text-slate-400 mt-1">Use the AI tools to start generating data.</p>
        </div>
      )}
    </div>
  );
}
