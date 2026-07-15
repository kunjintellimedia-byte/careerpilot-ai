import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { analyticsAPI } from '../../services/api';
import { useAuthStore } from '../../store/authStore';
import { useNavigate } from 'react-router-dom';
import { TrendingUp, BrainCircuit, Map, MessageSquare, ArrowRight, Activity, BarChart3 } from 'lucide-react';

const StatCard = ({ label, value, suffix = '', color = 'blue', icon: Icon, description }) => {
  const colorMap = {
    blue: 'bg-blue-50 text-blue-600',
    purple: 'bg-purple-50 text-purple-600',
    green: 'bg-green-50 text-green-600',
    amber: 'bg-amber-50 text-amber-600',
  };
  return (
    <motion.div whileHover={{ y: -2 }} className="card card-hover p-6">
      <div className="flex items-start justify-between mb-4">
        <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${colorMap[color]}`}>
          <Icon size={20} />
        </div>
      </div>
      <div className="text-3xl font-bold text-slate-900 mb-1">
        {value}<span className="text-lg text-slate-400 font-medium">{suffix}</span>
      </div>
      <div className="text-sm font-medium text-slate-700">{label}</div>
      {description && <div className="text-xs text-slate-400 mt-1">{description}</div>}
    </motion.div>
  );
};

const QuickAction = ({ label, description, icon: Icon, color, path, navigate }) => (
  <motion.button whileHover={{ y: -1 }} onClick={() => navigate(path)}
    className="card card-hover p-5 text-left w-full flex items-center gap-4 group">
    <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${color} flex-shrink-0`}>
      <Icon size={18} />
    </div>
    <div className="min-w-0">
      <div className="text-sm font-semibold text-slate-900">{label}</div>
      <div className="text-xs text-slate-500 truncate">{description}</div>
    </div>
    <ArrowRight size={16} className="text-slate-400 group-hover:text-slate-600 ml-auto flex-shrink-0 transition-colors" />
  </motion.button>
);

const Skeleton = ({ className }) => <div className={`animate-skeleton bg-slate-200 rounded-xl ${className}`} />;

export default function Dashboard() {
  const { user } = useAuthStore();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsAPI.getDashboard()
      .then(r => setData(r.data))
      .catch(() => setData({ total_analyses: 0, event_counts: {}, recent_activity: [] }))
      .finally(() => setLoading(false));
  }, []);

  const score = data?.latest_placement_score || 0;
  const readiness = data?.latest_readiness || 0;

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Welcome Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Welcome back, {user?.name || user?.email?.split('@')[0] || 'Student'} 👋
          </h1>
          <p className="text-slate-500 mt-1 text-sm">Here's an overview of your career readiness.</p>
        </div>
        <button onClick={() => navigate('/career-prediction')} className="btn-primary">
          <BrainCircuit size={16} /> Run AI Analysis
        </button>
      </div>

      {/* Stats Row */}
      {loading ? (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => <Skeleton key={i} className="h-36" />)}
        </div>
      ) : (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Placement Score" value={score} suffix="/100" color="blue" icon={BarChart3} description={score > 0 ? 'Based on last analysis' : 'Run analysis to get score'} />
          <StatCard label="Skill Readiness" value={readiness} suffix="%" color="purple" icon={TrendingUp} description="For target career" />
          <StatCard label="Analyses Run" value={data?.total_analyses || 0} color="green" icon={Activity} description="Total AI sessions" />
          <StatCard label="Activities" value={data?.recent_activity?.length || 0} color="amber" icon={BrainCircuit} description="Recent events" />
        </div>
      )}

      {/* Quick Actions */}
      <div>
        <h2 className="section-title mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <QuickAction label="Career Prediction" description="Discover ideal careers" icon={BrainCircuit} color="bg-blue-50 text-blue-600" path="/career-prediction" navigate={navigate} />
          <QuickAction label="Skill Gap Analysis" description="Find missing skills" icon={TrendingUp} color="bg-purple-50 text-purple-600" path="/skill-gap" navigate={navigate} />
          <QuickAction label="Learning Roadmap" description="Generate your plan" icon={Map} color="bg-green-50 text-green-600" path="/roadmap" navigate={navigate} />
          <QuickAction label="Interview Prep" description="Practice questions" icon={MessageSquare} color="bg-amber-50 text-amber-600" path="/interview" navigate={navigate} />
        </div>
      </div>

      {/* Recent Activity */}
      <div>
        <h2 className="section-title mb-4">Recent Activity</h2>
        <div className="card overflow-hidden">
          {loading ? (
            <div className="p-6 space-y-4">{[...Array(4)].map((_, i) => <Skeleton key={i} className="h-10" />)}</div>
          ) : data?.recent_activity?.length > 0 ? (
            <div className="divide-y divide-slate-100">
              {data.recent_activity.map((ev, i) => (
                <div key={i} className="flex items-center justify-between px-6 py-4 hover:bg-slate-50 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="w-2 h-2 rounded-full bg-primary-500" />
                    <span className="text-sm font-medium text-slate-900 capitalize">
                      {ev.event_type.replace(/_/g, ' ')}
                    </span>
                  </div>
                  <span className="text-xs text-slate-400">{new Date(ev.created_at).toLocaleDateString()}</span>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-16 px-6 text-center">
              <div className="w-14 h-14 rounded-2xl bg-slate-100 flex items-center justify-center mb-4">
                <Activity size={24} className="text-slate-400" />
              </div>
              <p className="font-medium text-slate-700">No activity yet</p>
              <p className="text-sm text-slate-400 mt-1">Use the AI tools above to get started.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
