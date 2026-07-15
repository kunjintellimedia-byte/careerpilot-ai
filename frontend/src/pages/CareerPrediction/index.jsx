import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { aiAPI, profileAPI } from '../../services/api';
import toast from 'react-hot-toast';
import { BrainCircuit, Loader2, TrendingUp, Award, ChevronRight } from 'lucide-react';
import { RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer, PolarRadiusAxis } from 'recharts';

const ConfidenceBar = ({ value, color = 'bg-primary-500' }) => (
  <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
    <motion.div initial={{ width: 0 }} animate={{ width: `${value}%` }} transition={{ duration: 1, ease: 'easeOut' }}
      className={`h-full rounded-full ${color}`} />
  </div>
);

export default function CareerPrediction() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handlePredict = async () => {
    setLoading(true);
    try {
      const profileRes = await profileAPI.getSkillsSummary();
      const { skills, cgpa } = profileRes.data;
      if (!skills?.length) { toast.error('Please add skills to your profile first.'); return; }
      const res = await aiAPI.predictCareer({ skills, cgpa: cgpa || 7.0, interests: [] });
      setResult(res.data);
      toast.success('Analysis complete!');
    } catch { toast.error('Prediction failed. Please try again.'); }
    finally { setLoading(false); }
  };

  const topCareer = result?.top_career;
  const predictions = result?.predictions || [];

  // Radar chart data from top 5 predictions
  const radarData = predictions.slice(0, 5).map(p => ({
    subject: p.career.replace(' Developer', ' Dev').replace(' Engineer', ' Eng'),
    value: p.confidence,
  }));

  return (
    <div className="animate-fade-in max-w-5xl">
      <div className="mb-8">
        <h1 className="page-title">Career Prediction</h1>
        <p className="text-slate-500 mt-1 text-sm">AI-powered career matching using your skills profile.</p>
      </div>

      {/* CTA */}
      {!result && (
        <div className="card p-12 flex flex-col items-center text-center">
          <div className="w-16 h-16 rounded-2xl bg-primary-50 flex items-center justify-center mb-5">
            <BrainCircuit size={28} className="text-primary-600" />
          </div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">Discover Your Ideal Career</h2>
          <p className="text-slate-500 text-sm max-w-md mb-8">
            Our ensemble ML model (Random Forest + Naive Bayes) analyzes your skills, CGPA, and interests to predict your best-fit tech careers.
          </p>
          <button onClick={handlePredict} disabled={loading} className="btn-primary px-8 py-3 text-base">
            {loading ? <><Loader2 size={18} className="animate-spin" /> Analyzing...</> : <><BrainCircuit size={18} /> Run Prediction</>}
          </button>
        </div>
      )}

      {result && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
          {/* Top Match Banner */}
          <div className="card p-6 bg-gradient-to-r from-primary-600 to-secondary-600 text-white">
            <div className="flex items-start justify-between">
              <div>
                <div className="flex items-center gap-2 mb-2">
                  <Award size={18} className="text-yellow-300" />
                  <span className="text-sm font-medium text-blue-100">Best Match</span>
                </div>
                <h2 className="text-3xl font-bold mb-2">{topCareer}</h2>
                <p className="text-blue-100 text-sm">{predictions[0]?.confidence}% confidence match based on your profile.</p>
              </div>
              <button onClick={() => setResult(null)} className="text-white/70 hover:text-white text-sm underline">
                Re-analyze
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Career List */}
            <div className="card overflow-hidden">
              <div className="px-6 py-4 border-b border-slate-100">
                <h3 className="font-semibold text-slate-900">All Predictions</h3>
              </div>
              <div className="divide-y divide-slate-100">
                {predictions.map((pred, idx) => (
                  <div key={idx} className="px-6 py-4">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium text-slate-900 text-sm">{pred.career}</span>
                      <span className="text-sm font-bold text-primary-600">{pred.confidence}%</span>
                    </div>
                    <ConfidenceBar value={pred.confidence} color={idx === 0 ? 'bg-primary-500' : 'bg-slate-300'} />
                    <div className="flex justify-between mt-1">
                      <span className="text-xs text-slate-400">Skill match: {pred.skill_match}%</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Radar Chart */}
            <div className="card p-6">
              <h3 className="font-semibold text-slate-900 mb-4">Career Compatibility Radar</h3>
              <ResponsiveContainer width="100%" height={260}>
                <RadarChart data={radarData}>
                  <PolarGrid stroke="#e2e8f0" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: '#64748b', fontSize: 11 }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10 }} />
                  <Radar name="Match" dataKey="value" stroke="#2563EB" fill="#2563EB" fillOpacity={0.15} strokeWidth={2} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
}
