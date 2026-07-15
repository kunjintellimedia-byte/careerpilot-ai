import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { aiAPI, profileAPI } from '../../services/api';
import toast from 'react-hot-toast';
import { Map, Loader2, ChevronDown, ChevronUp, CheckCircle2, Clock, BookOpen, ExternalLink, RefreshCw } from 'lucide-react';
import { clsx } from 'clsx';

const PHASE_STYLES = {
  Foundation: { bg: 'bg-blue-50', text: 'text-blue-700', border: 'border-blue-200', dot: 'bg-blue-500' },
  Development: { bg: 'bg-purple-50', text: 'text-purple-700', border: 'border-purple-200', dot: 'bg-purple-500' },
  Advanced: { bg: 'bg-cyan-50', text: 'text-cyan-700', border: 'border-cyan-200', dot: 'bg-cyan-500' },
};

const WeekCard = ({ week, index }) => {
  const [open, setOpen] = useState(index === 0);
  const phase = PHASE_STYLES[week.phase] || PHASE_STYLES.Foundation;

  return (
    <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: index * 0.05 }}
      className="card overflow-hidden">
      <button onClick={() => setOpen(!open)} className="w-full flex items-center gap-4 p-5 text-left hover:bg-slate-50 transition-colors">
        {/* Week number */}
        <div className={clsx('w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 font-bold text-sm', phase.bg, phase.text)}>
          W{week.week}
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className={clsx('badge text-xs', phase.bg, phase.text, `border ${phase.border}`)}>{week.phase}</span>
            <span className="text-xs text-slate-400">{week.hours}h estimated</span>
          </div>
          <p className="font-medium text-slate-900 text-sm truncate">{week.milestone}</p>
        </div>

        <div className="flex items-center gap-2 flex-shrink-0">
          <div className="hidden sm:flex flex-wrap gap-1">
            {week.skills.slice(0, 2).map((s, i) => (
              <span key={i} className="badge-slate text-xs">{s.replace(' (continued)', '…')}</span>
            ))}
            {week.skills.length > 2 && <span className="badge-slate text-xs">+{week.skills.length - 2}</span>}
          </div>
          {open ? <ChevronUp size={16} className="text-slate-400" /> : <ChevronDown size={16} className="text-slate-400" />}
        </div>
      </button>

      <AnimatePresence>
        {open && (
          <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }} className="overflow-hidden">
            <div className="px-5 pb-5 pt-0 border-t border-slate-100">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                {/* Skills */}
                <div>
                  <div className="flex items-center gap-2 mb-3">
                    <BookOpen size={14} className="text-slate-400" />
                    <span className="text-xs font-semibold text-slate-600 uppercase tracking-wide">Skills to Learn</span>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {week.skills.map((s, i) => (
                      <span key={i} className={clsx('badge text-xs', phase.bg, phase.text, `border ${phase.border}`)}>{s}</span>
                    ))}
                  </div>
                </div>

                {/* Resources */}
                <div>
                  <div className="flex items-center gap-2 mb-3">
                    <ExternalLink size={14} className="text-slate-400" />
                    <span className="text-xs font-semibold text-slate-600 uppercase tracking-wide">Resources</span>
                  </div>
                  <ul className="space-y-1.5">
                    {week.resources.map((r, i) => {
                      const isUrl = r.includes('http');
                      const [label, url] = r.includes(': http') ? r.split(': ') : [r, null];
                      return (
                        <li key={i} className="text-sm text-slate-600 flex items-start gap-2">
                          <div className={clsx('w-1.5 h-1.5 rounded-full mt-2 flex-shrink-0', phase.dot)} />
                          {url ? (
                            <a href={url} target="_blank" rel="noopener noreferrer"
                              className="text-primary-600 hover:underline">{label}</a>
                          ) : <span>{r}</span>}
                        </li>
                      );
                    })}
                  </ul>
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
};

export default function Roadmap() {
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [roadmap, setRoadmap] = useState(null);
  const [userProfile, setUserProfile] = useState(null);

  useEffect(() => {
    Promise.all([aiAPI.getRoadmap(), profileAPI.getSkillsSummary()])
      .then(([rRes, pRes]) => {
        if (rRes.data.has_roadmap) setRoadmap(rRes.data);
        setUserProfile(pRes.data);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const handleGenerate = async () => {
    if (!userProfile?.career_goal) {
      toast.error('Please set a career goal in your Profile first.');
      return;
    }
    setGenerating(true);
    try {
      // Step 1: get skill gap to find missing skills
      const gapRes = await aiAPI.skillGap({
        skills: userProfile.skills || [],
        target_career: userProfile.career_goal,
      });
      const missingSkills = (gapRes.data.missing_skills || []).map(m => m.skill);

      // Step 2: generate roadmap — USE THE RESPONSE DIRECTLY (bug fix: no race condition)
      const genRes = await aiAPI.generateRoadmap({
        target_career: userProfile.career_goal,
        missing_skills: missingSkills,
        total_weeks: 12,
      });

      // The generate endpoint returns the full roadmap object
      // Also fetch saved version to get id/progress info
      const savedRes = await aiAPI.getRoadmap();
      setRoadmap(savedRes.data.has_roadmap ? savedRes.data : {
        has_roadmap: true,
        career_target: userProfile.career_goal,
        total_weeks: 12,
        progress_percent: 0,
        weeks: genRes.data.weeks || [],
      });
      toast.success('Roadmap generated!');
    } catch (err) {
      toast.error('Failed to generate roadmap. Please try again.');
    } finally {
      setGenerating(false);
    }
  };

  if (loading) return (
    <div className="space-y-4 animate-fade-in">
      {[...Array(4)].map((_, i) => <div key={i} className="card h-20 animate-skeleton bg-slate-200/60" />)}
    </div>
  );

  return (
    <div className="animate-fade-in max-w-4xl">
      <div className="mb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="page-title">Learning Roadmap</h1>
          <p className="text-slate-500 mt-1 text-sm">Week-by-week plan generated by our Expert System AI.</p>
        </div>
        <button onClick={handleGenerate} disabled={generating} className="btn-primary">
          {generating ? <Loader2 size={16} className="animate-spin" /> : <RefreshCw size={16} />}
          {roadmap ? 'Regenerate Plan' : 'Generate Plan'}
        </button>
      </div>

      {generating && (
        <div className="card p-12 flex flex-col items-center text-center mb-6">
          <Loader2 size={36} className="text-primary-600 animate-spin mb-4" />
          <p className="font-semibold text-slate-900">AI is designing your curriculum...</p>
          <p className="text-sm text-slate-500 mt-1">Using backward chaining expert system</p>
        </div>
      )}

      {!roadmap && !generating && (
        <div className="card p-16 flex flex-col items-center text-center">
          <div className="w-16 h-16 rounded-2xl bg-green-50 flex items-center justify-center mb-5">
            <Map size={28} className="text-green-600" />
          </div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">No Roadmap Yet</h2>
          <p className="text-slate-500 text-sm max-w-sm mb-6">
            Set a career goal in your profile, then click Generate Plan to get a personalized week-by-week curriculum.
          </p>
          <button onClick={handleGenerate} className="btn-primary">
            <Map size={16} /> Generate My Roadmap
          </button>
        </div>
      )}

      {roadmap && !generating && (
        <>
          {/* Header card */}
          <div className="card p-6 mb-6 bg-gradient-to-r from-primary-600 to-secondary-600 text-white">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-blue-100 text-sm mb-1">{roadmap.total_weeks}-Week Learning Plan</p>
                <h2 className="text-2xl font-bold">{roadmap.career_target}</h2>
              </div>
              <div className="text-right">
                <div className="text-3xl font-bold">{Math.round(roadmap.progress_percent || 0)}%</div>
                <div className="text-blue-100 text-sm">Progress</div>
              </div>
            </div>
            {/* Progress bar */}
            <div className="mt-4 h-2 bg-white/20 rounded-full overflow-hidden">
              <div className="h-full bg-white rounded-full" style={{ width: `${roadmap.progress_percent || 0}%` }} />
            </div>
          </div>

          {/* Phase legend */}
          <div className="flex flex-wrap gap-2 mb-4">
            {Object.entries(PHASE_STYLES).map(([phase, s]) => (
              <span key={phase} className={clsx('badge', s.bg, s.text, `border ${s.border}`)}>
                <span className={clsx('w-1.5 h-1.5 rounded-full', s.dot)} />
                {phase} Phase
              </span>
            ))}
          </div>

          {/* Week cards */}
          <div className="space-y-3">
            {(roadmap.weeks || []).map((week, i) => (
              <WeekCard key={i} week={week} index={i} />
            ))}
          </div>
        </>
      )}
    </div>
  );
}
