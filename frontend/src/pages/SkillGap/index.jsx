import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { aiAPI, profileAPI } from '../../services/api';
import toast from 'react-hot-toast';
import { TrendingUp, Loader2, ChevronDown, ChevronUp } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import { clsx } from 'clsx';

const CAREERS = [
  'Full Stack Developer','Backend Developer','Frontend Developer','Data Scientist','AI/ML Engineer',
  'Cloud Engineer','DevOps Engineer','Mobile Developer','Cybersecurity Analyst',
  'Database Administrator','UI/UX Designer','Blockchain Developer'
];

const PRIORITY_COLORS = {
  Critical: 'badge-red',
  High: 'badge-yellow',
  Medium: 'badge-blue',
  Low: 'badge-slate',
};

export default function SkillGap() {
  const [careers, setCareers] = useState(CAREERS);
  const [targetCareer, setTargetCareer] = useState('');
  const [userSkills, setUserSkills] = useState([]);
  const [result, setResult] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [showAll, setShowAll] = useState(false);

  useEffect(() => {
    Promise.all([aiAPI.getCareers(), profileAPI.getSkillsSummary()])
      .then(([cRes, pRes]) => {
        if (cRes.data.careers?.length) setCareers(cRes.data.careers);
        setUserSkills(pRes.data.skills || []);
        if (pRes.data.career_goal) setTargetCareer(pRes.data.career_goal);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const handleAnalyze = async () => {
    if (!targetCareer) { toast.error('Please select a target career'); return; }
    setAnalyzing(true);
    try {
      const res = await aiAPI.skillGap({ skills: userSkills, target_career: targetCareer });
      setResult(res.data);
      toast.success('Analysis complete!');
    } catch { toast.error('Analysis failed. Please try again.'); }
    finally { setAnalyzing(false); }
  };

  const pieData = result ? [
    { name: 'Covered', value: result.skills_covered },
    { name: 'Missing', value: result.skills_missing },
  ] : [];

  const visibleSkills = showAll ? result?.missing_skills : result?.missing_skills?.slice(0, 6);

  return (
    <div className="animate-fade-in max-w-5xl">
      <div className="mb-8">
        <h1 className="page-title">Skill Gap Analyzer</h1>
        <p className="text-slate-500 mt-1 text-sm">Find out exactly what skills you are missing for your dream role.</p>
      </div>

      {/* Controls */}
      <div className="card p-5 flex flex-col sm:flex-row gap-3 mb-6">
        <select value={targetCareer} onChange={(e) => setTargetCareer(e.target.value)} className="input flex-1">
          <option value="">Select target career...</option>
          {careers.map(c => <option key={c} value={c}>{c}</option>)}
        </select>
        <button onClick={handleAnalyze} disabled={analyzing || loading} className="btn-primary px-6">
          {analyzing ? <><Loader2 size={16} className="animate-spin" /> Analyzing...</> : <><TrendingUp size={16} /> Analyze Gaps</>}
        </button>
      </div>

      {/* Results */}
      {result && (
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Donut chart */}
            <div className="card p-6 flex flex-col items-center">
              <h3 className="font-semibold text-slate-900 mb-4 self-start">Skill Coverage</h3>
              <ResponsiveContainer width="100%" height={160}>
                <PieChart>
                  <Pie data={pieData} cx="50%" cy="50%" innerRadius={45} outerRadius={70} dataKey="value" strokeWidth={0}>
                    <Cell fill="#16A34A" />
                    <Cell fill="#DC2626" />
                  </Pie>
                  <Tooltip formatter={(v, n) => [`${v} skills`, n]} />
                </PieChart>
              </ResponsiveContainer>
              <div className="flex gap-4 mt-2 text-sm">
                <div className="flex items-center gap-1.5"><div className="w-3 h-3 rounded-full bg-green-600" /><span>Covered ({result.skills_covered})</span></div>
                <div className="flex items-center gap-1.5"><div className="w-3 h-3 rounded-full bg-red-600" /><span>Missing ({result.skills_missing})</span></div>
              </div>
            </div>

            {/* Readiness stats */}
            <div className="card p-6 md:col-span-2">
              <h3 className="font-semibold text-slate-900 mb-5">Readiness Overview</h3>
              <div className="mb-4">
                <div className="flex justify-between text-sm mb-1.5">
                  <span className="text-slate-600">Skill Readiness</span>
                  <span className="font-bold" style={{ color: result.status_color }}>{result.readiness_percentage}%</span>
                </div>
                <div className="h-3 bg-slate-100 rounded-full overflow-hidden">
                  <motion.div initial={{ width: 0 }} animate={{ width: `${result.readiness_percentage}%` }}
                    transition={{ duration: 1.2, ease: 'easeOut' }}
                    className="h-full rounded-full" style={{ background: result.status_color }} />
                </div>
              </div>
              <div className="grid grid-cols-3 gap-4 mt-6">
                {[
                  { l: 'Required', v: result.total_required, c: 'text-slate-900' },
                  { l: 'Covered', v: result.skills_covered, c: 'text-green-600' },
                  { l: 'Missing', v: result.skills_missing, c: 'text-red-600' },
                ].map(({ l, v, c }) => (
                  <div key={l} className="text-center p-4 bg-slate-50 rounded-xl">
                    <div className={`text-2xl font-bold ${c}`}>{v}</div>
                    <div className="text-xs text-slate-500 mt-1">{l}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Missing Skills */}
          <div className="card overflow-hidden">
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
              <h3 className="font-semibold text-slate-900">Missing Skills ({result.missing_skills.length})</h3>
              <span className="badge-red text-xs">Action Required</span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 p-4">
              {visibleSkills?.map((ms, i) => (
                <div key={i} className="flex items-center justify-between p-3 bg-slate-50 rounded-xl border border-slate-100">
                  <span className="text-sm font-medium text-slate-800">{ms.skill}</span>
                  <span className={clsx('badge text-xs', PRIORITY_COLORS[ms.priority] || 'badge-slate')}>{ms.priority}</span>
                </div>
              ))}
            </div>
            {result.missing_skills.length > 6 && (
              <div className="px-6 pb-4 text-center">
                <button onClick={() => setShowAll(!showAll)} className="btn-ghost text-primary-600 text-sm">
                  {showAll ? <><ChevronUp size={14} /> Show Less</> : <><ChevronDown size={14} /> Show {result.missing_skills.length - 6} more</>}
                </button>
              </div>
            )}
          </div>
        </motion.div>
      )}
    </div>
  );
}
