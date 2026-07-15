import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { BrainCircuit, TrendingUp, Map, MessageSquare, Upload, ArrowRight, Star, Users, BarChart3, Zap } from 'lucide-react';

const STATS = [
  { value: '2,000+', label: 'Student Profiles Analyzed' },
  { value: '15+', label: 'Career Paths Supported' },
  { value: '94%', label: 'Placement Prediction Accuracy' },
  { value: '7', label: 'AI Modules' },
];

const FEATURES = [
  { icon: BrainCircuit, title: 'Career Prediction', desc: 'Ensemble ML model predicts your ideal career with confidence scores.', color: 'bg-blue-50 text-blue-600' },
  { icon: TrendingUp, title: 'Skill Gap Analysis', desc: 'Expert system identifies missing skills using forward and backward chaining.', color: 'bg-purple-50 text-purple-600' },
  { icon: Map, title: 'Learning Roadmap', desc: 'Personalized week-by-week curriculum powered by dependency graph AI.', color: 'bg-green-50 text-green-600' },
  { icon: MessageSquare, title: 'Interview Prep', desc: 'Practice technical, coding, HR and MCQ questions by difficulty level.', color: 'bg-amber-50 text-amber-600' },
  { icon: Upload, title: 'Resume Parser', desc: 'NLP + TF-IDF based skill extraction from your resume PDF.', color: 'bg-cyan-50 text-cyan-600' },
  { icon: BarChart3, title: 'Placement Score', desc: 'Bayesian probability model quantifies your overall job readiness.', color: 'bg-red-50 text-red-600' },
];

const STEPS = [
  { num: '01', title: 'Create Profile', desc: 'Add your skills, CGPA, and career goals.' },
  { num: '02', title: 'Run AI Analysis', desc: 'Get career predictions and skill gap reports instantly.' },
  { num: '03', title: 'Follow Roadmap', desc: 'Execute your personalized learning plan week by week.' },
  { num: '04', title: 'Get Placed', desc: 'Practice interviews and track your readiness score.' },
];

export default function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Navbar */}
      <header className="sticky top-0 z-50 bg-white/80 backdrop-blur border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-primary-600 flex items-center justify-center">
              <BrainCircuit size={16} className="text-white" />
            </div>
            <span className="font-bold text-slate-900">CareerPilot AI</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/login" className="btn-ghost">Log in</Link>
            <button onClick={() => navigate('/login')} className="btn-primary">Get Started</button>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-6xl mx-auto px-6 pt-20 pb-16 text-center">
        <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
          <div className="inline-flex items-center gap-2 badge-blue py-1.5 px-4 mb-6 text-sm">
            <Zap size={14} /> AI-Powered Career Guidance Platform
          </div>
          <h1 className="text-5xl md:text-6xl font-bold text-slate-900 leading-tight mb-6">
            Know your future<br />
            <span className="text-primary-600">before you graduate.</span>
          </h1>
          <p className="text-xl text-slate-500 max-w-2xl mx-auto mb-10">
            CareerPilot AI analyzes your skills, predicts ideal career paths, identifies gaps, and builds a personalized roadmap to get you placed.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <button onClick={() => navigate('/login')} className="btn-primary px-8 py-3.5 text-base">
              Start for Free <ArrowRight size={18} />
            </button>
          </div>
        </motion.div>
      </section>

      {/* Stats */}
      <section className="border-y border-slate-200 bg-white">
        <div className="max-w-6xl mx-auto px-6 py-12">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
            {STATS.map((s, i) => (
              <motion.div key={i} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }}
                className="text-center">
                <div className="text-4xl font-bold text-primary-600 mb-1">{s.value}</div>
                <div className="text-sm text-slate-500">{s.label}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-6 py-20">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-slate-900 mb-3">Everything you need to get placed</h2>
          <p className="text-slate-500 max-w-xl mx-auto">Seven AI modules working together to give you a complete career advantage.</p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {FEATURES.map((f, i) => (
            <motion.div key={i} initial={{ opacity: 0, y: 16 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}
              transition={{ delay: i * 0.08 }}
              className="card card-hover p-6">
              <div className={`w-10 h-10 rounded-xl flex items-center justify-center mb-4 ${f.color}`}>
                <f.icon size={20} />
              </div>
              <h3 className="font-semibold text-slate-900 mb-2">{f.title}</h3>
              <p className="text-sm text-slate-500 leading-relaxed">{f.desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="bg-white border-y border-slate-200">
        <div className="max-w-6xl mx-auto px-6 py-20">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-slate-900 mb-3">How it works</h2>
            <p className="text-slate-500">Go from student to placed professional in 4 steps.</p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {STEPS.map((s, i) => (
              <div key={i} className="text-center">
                <div className="w-12 h-12 rounded-2xl bg-primary-600 text-white flex items-center justify-center font-bold text-lg mx-auto mb-4">{s.num}</div>
                <h3 className="font-semibold text-slate-900 mb-2">{s.title}</h3>
                <p className="text-sm text-slate-500">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-6xl mx-auto px-6 py-20 text-center">
        <div className="card p-14 bg-primary-600">
          <h2 className="text-3xl font-bold text-white mb-4">Ready to pilot your career?</h2>
          <p className="text-blue-100 mb-8 max-w-md mx-auto">Join thousands of students using AI to bridge the gap between college and industry.</p>
          <button onClick={() => navigate('/login')} className="bg-white text-primary-600 font-semibold px-8 py-3 rounded-xl hover:bg-blue-50 transition-colors inline-flex items-center gap-2">
            Get Started Free <ArrowRight size={18} />
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 py-8">
        <div className="max-w-6xl mx-auto px-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-slate-400">
          <div className="flex items-center gap-2">
            <BrainCircuit size={16} className="text-primary-600" />
            <span className="font-semibold text-slate-700">CareerPilot AI</span>
          </div>
          <p>© 2026 CareerPilot AI. Built with FastAPI + React.</p>
        </div>
      </footer>
    </div>
  );
}
