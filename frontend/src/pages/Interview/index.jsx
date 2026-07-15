import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { aiAPI, profileAPI } from '../../services/api';
import toast from 'react-hot-toast';
import { MessageSquare, Loader2, Eye, EyeOff, ChevronDown, Filter } from 'lucide-react';
import { clsx } from 'clsx';

const CAREERS = [
  'Full Stack Developer','Backend Developer','Frontend Developer','Data Scientist','AI/ML Engineer',
  'Cloud Engineer','DevOps Engineer','Mobile Developer','Cybersecurity Analyst',
];

const TYPE_COLORS = {
  Technical: 'badge-blue',
  Coding: 'badge-purple',
  HR: 'badge-green',
  MCQ: 'badge-yellow',
};

const DIFF_COLORS = {
  Easy: 'badge-green',
  Medium: 'badge-yellow',
  Hard: 'badge-red',
};

const TYPE_BORDERS = {
  Technical: 'border-l-blue-500',
  Coding: 'border-l-purple-500',
  HR: 'border-l-green-500',
  MCQ: 'border-l-yellow-500',
};

export default function InterviewPrep() {
  const [career, setCareer] = useState('');
  const [type, setType] = useState('All');
  const [difficulty, setDifficulty] = useState('All');
  const [questions, setQuestions] = useState([]);
  const [fetching, setFetching] = useState(false);
  const [revealed, setRevealed] = useState({});

  useEffect(() => {
    profileAPI.getSkillsSummary()
      .then(r => { if (r.data.career_goal) setCareer(r.data.career_goal); })
      .catch(() => {});
  }, []);

  const handleGenerate = async () => {
    if (!career) { toast.error('Please select a career role'); return; }
    setFetching(true);
    setRevealed({});
    try {
      const params = { career, count: 10 };
      if (type !== 'All') params.question_type = type;
      if (difficulty !== 'All') params.difficulty = difficulty;
      const res = await aiAPI.interviewQuestions(params);
      setQuestions(res.data.questions || []);
      if (!res.data.questions?.length) toast('No questions found for this filter combination.', { icon: 'ℹ️' });
    } catch { toast.error('Failed to fetch questions'); }
    finally { setFetching(false); }
  };

  const toggleReveal = (id) => setRevealed(p => ({ ...p, [id]: !p[id] }));

  return (
    <div className="animate-fade-in max-w-4xl">
      <div className="mb-8">
        <h1 className="page-title">Interview Simulator</h1>
        <p className="text-slate-500 mt-1 text-sm">Practice questions tailored to your target role and difficulty level.</p>
      </div>

      {/* Filters */}
      <div className="card p-5 mb-6">
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <select value={career} onChange={e => setCareer(e.target.value)} className="input sm:col-span-2">
            <option value="">Select role...</option>
            {CAREERS.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
          <select value={type} onChange={e => setType(e.target.value)} className="input">
            <option value="All">All Types</option>
            <option value="Technical">Technical</option>
            <option value="Coding">Coding</option>
            <option value="HR">HR</option>
            <option value="MCQ">MCQ</option>
          </select>
          <select value={difficulty} onChange={e => setDifficulty(e.target.value)} className="input">
            <option value="All">All Levels</option>
            <option value="Easy">Easy</option>
            <option value="Medium">Medium</option>
            <option value="Hard">Hard</option>
          </select>
        </div>
        <div className="flex items-center justify-between mt-3 pt-3 border-t border-slate-100">
          <span className="text-sm text-slate-500">{questions.length > 0 ? `${questions.length} questions loaded` : 'Choose filters and generate'}</span>
          <button onClick={handleGenerate} disabled={fetching} className="btn-primary">
            {fetching ? <><Loader2 size={15} className="animate-spin" /> Loading...</> : <><MessageSquare size={15} /> Generate Questions</>}
          </button>
        </div>
      </div>

      {/* Questions */}
      <div className="space-y-3">
        <AnimatePresence>
          {questions.map((q, i) => (
            <motion.div key={q.id || i} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className={clsx('card overflow-hidden border-l-4', TYPE_BORDERS[q.type] || 'border-l-slate-300')}>
              <div className="p-5">
                <div className="flex items-start justify-between gap-4 mb-3">
                  <span className="text-sm font-semibold text-slate-900 leading-snug flex-1">
                    <span className="text-slate-400 mr-2">{i + 1}.</span>{q.question}
                  </span>
                  <div className="flex items-center gap-1.5 flex-shrink-0">
                    <span className={clsx('badge text-xs', TYPE_COLORS[q.type] || 'badge-slate')}>{q.type}</span>
                    <span className={clsx('badge text-xs', DIFF_COLORS[q.difficulty] || 'badge-slate')}>{q.difficulty}</span>
                  </div>
                </div>

                <button onClick={() => toggleReveal(q.id || i)}
                  className="flex items-center gap-1.5 text-xs font-medium text-primary-600 hover:text-primary-700 transition-colors">
                  {revealed[q.id || i] ? <><EyeOff size={13} /> Hide Answer</> : <><Eye size={13} /> Show Answer</>}
                </button>

                <AnimatePresence>
                  {revealed[q.id || i] && (
                    <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.2 }} className="overflow-hidden">
                      <div className={clsx('mt-3 pt-3 border-t border-slate-100',
                        q.type === 'Coding' ? 'bg-slate-900 text-green-400 rounded-xl p-4 font-mono text-xs leading-relaxed' : '')}>
                        {q.type !== 'Coding' ? (
                          <p className="text-sm text-slate-700 leading-relaxed">{q.answer}</p>
                        ) : (
                          <pre className="whitespace-pre-wrap text-xs">{q.answer}</pre>
                        )}
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {questions.length === 0 && !fetching && (
          <div className="flex flex-col items-center justify-center py-20 text-center">
            <div className="w-14 h-14 rounded-2xl bg-slate-100 flex items-center justify-center mb-4">
              <MessageSquare size={24} className="text-slate-400" />
            </div>
            <p className="font-medium text-slate-700">No questions yet</p>
            <p className="text-sm text-slate-400 mt-1">Select a role and click Generate Questions to start.</p>
          </div>
        )}
      </div>
    </div>
  );
}
