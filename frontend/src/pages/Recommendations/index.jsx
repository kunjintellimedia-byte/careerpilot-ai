import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { recommendationsAPI, profileAPI, aiAPI } from '../../services/api';
import toast from 'react-hot-toast';
import { BookOpen, FolderKanban, Award, Tv, ExternalLink, Loader2, Sparkles, Globe } from 'lucide-react';
import { clsx } from 'clsx';

const TABS = [
  { key: 'courses', label: 'Courses', icon: BookOpen },
  { key: 'projects', label: 'Projects', icon: FolderKanban },
  { key: 'certificates', label: 'Certificates', icon: Award },
  { key: 'youtube_playlists', label: 'YouTube', icon: Tv },
  { key: 'learning_websites', label: 'Websites', icon: Globe },
];

const LEVEL_COLORS = {
  Beginner: 'badge-green',
  Intermediate: 'badge-blue',
  Advanced: 'badge-purple',
};

const CourseCard = ({ item }) => (
  <div className="card card-hover p-5 flex flex-col">
    <div className="flex items-start justify-between mb-3">
      <span className="badge-blue text-xs">{item.platform}</span>
      <span className={clsx('badge text-xs', LEVEL_COLORS[item.level] || 'badge-slate')}>{item.level}</span>
    </div>
    <h3 className="font-semibold text-slate-900 text-sm mb-1 flex-1">{item.title}</h3>
    <div className="flex items-center justify-between mt-4">
      <span className="text-xs text-slate-400">{item.duration_hours}h • {item.is_free ? 'Free' : 'Paid'}</span>
      {item.url && item.url !== '#' && (
        <a href={item.url} target="_blank" rel="noopener noreferrer" className="btn-ghost py-1 px-2 text-xs text-primary-600">
          View <ExternalLink size={12} />
        </a>
      )}
    </div>
  </div>
);

const ProjectCard = ({ item }) => (
  <div className="card card-hover p-5">
    <div className="flex items-start justify-between mb-2">
      <h3 className="font-semibold text-slate-900 text-sm">{item.title}</h3>
      <span className={clsx('badge text-xs', item.difficulty === 'Hard' ? 'badge-red' : item.difficulty === 'Medium' ? 'badge-yellow' : 'badge-green')}>
        {item.difficulty}
      </span>
    </div>
    <p className="text-xs text-slate-500 mb-3 line-clamp-2">{item.description}</p>
    <div className="flex flex-wrap gap-1.5">
      {(item.tech_stack || '').split('|').slice(0, 4).map((t, i) => (
        <span key={i} className="badge-blue text-xs">{t.trim()}</span>
      ))}
    </div>
  </div>
);

const CertCard = ({ item }) => (
  <div className="card card-hover p-5 flex flex-col">
    <div className="flex items-center gap-2 mb-3">
      <Award size={16} className="text-amber-500" />
      <span className="text-xs text-slate-500">{item.provider}</span>
    </div>
    <h3 className="font-semibold text-slate-900 text-sm flex-1 mb-3">{item.title}</h3>
    <div className="flex items-center justify-between">
      <span className="text-sm font-bold text-amber-600">${item.cost_usd}</span>
      {item.url && item.url !== '#' && (
        <a href={item.url} target="_blank" rel="noopener noreferrer" className="btn-ghost py-1 px-2 text-xs text-primary-600">
          Details <ExternalLink size={12} />
        </a>
      )}
    </div>
  </div>
);

const TvCard = ({ item }) => (
  <div className="card card-hover p-5 border-l-4 border-red-500">
    <div className="flex items-center gap-2 mb-2">
      <Tv size={16} className="text-red-500" />
      <span className="text-xs text-slate-500">{item.channel} • {item.duration}</span>
    </div>
    <h3 className="font-semibold text-slate-900 text-sm mb-3">{item.title}</h3>
    {item.for_skill && <span className="badge-blue text-xs mb-3">For: {item.for_skill}</span>}
    <a href={item.url} target="_blank" rel="noopener noreferrer" className="btn-danger text-xs py-1.5 mt-auto">
      <Tv size={14} /> Watch Playlist
    </a>
  </div>
);

const WebsiteCard = ({ item }) => (
  <div className="card card-hover p-5">
    <div className="flex items-center justify-between mb-2">
      <h3 className="font-semibold text-slate-900 text-sm">{item.name}</h3>
      <span className={clsx('badge text-xs', item.free ? 'badge-green' : 'badge-yellow')}>
        {item.free ? 'Free' : 'Paid'}
      </span>
    </div>
    <p className="text-xs text-slate-500 mb-4">{item.focus}</p>
    <a href={item.url} target="_blank" rel="noopener noreferrer" className="btn-secondary text-xs py-1.5">
      <Globe size={12} /> Visit Site
    </a>
  </div>
);

const CARD_MAP = {
  courses: CourseCard,
  projects: ProjectCard,
  certificates: CertCard,
  youtube_playlists: TvCard,
  learning_websites: WebsiteCard,
};

export default function Recommendations() {
  const [activeTab, setActiveTab] = useState('courses');
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        // Try to get profile first to get career goal and skills for context
        let skills = [], careerGoal = 'Full Stack Developer', missingSkills = [];
        try {
          const profileRes = await profileAPI.getSkillsSummary();
          skills = profileRes.data.skills || [];
          careerGoal = profileRes.data.career_goal || careerGoal;
        } catch {}

        // Get recommendations
        const res = await recommendationsAPI.getAll();
        setData(res.data);
      } catch (err) {
        toast.error('Failed to load recommendations.');
        // Set empty data so page doesn't crash
        setData({ courses: [], projects: [], certificates: [], youtube_playlists: [], learning_websites: [], missing_skills_addressed: [] });
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  const activeItems = data?.[activeTab] || [];
  const CardComponent = CARD_MAP[activeTab];

  return (
    <div className="animate-fade-in max-w-6xl">
      <div className="mb-8">
        <h1 className="page-title">AI Recommendations</h1>
        <p className="text-slate-500 mt-1 text-sm">Curated learning resources to bridge your skill gaps.</p>
      </div>

      {/* Missing skills addressed */}
      {data?.missing_skills_addressed?.length > 0 && (
        <div className="card p-4 mb-6 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-primary-50 flex items-center justify-center flex-shrink-0">
            <Sparkles size={16} className="text-primary-600" />
          </div>
          <div className="min-w-0">
            <p className="text-sm font-medium text-slate-900">Targeting your skill gaps</p>
            <div className="flex flex-wrap gap-1.5 mt-1">
              {data.missing_skills_addressed.map(s => <span key={s} className="badge-blue text-xs">{s}</span>)}
            </div>
          </div>
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-1 mb-6 border-b border-slate-200 overflow-x-auto">
        {TABS.map(({ key, label, icon: Icon }) => {
          const count = data?.[key]?.length || 0;
          return (
            <button key={key} onClick={() => setActiveTab(key)}
              className={clsx(
                'flex items-center gap-2 px-4 py-2.5 text-sm font-medium border-b-2 whitespace-nowrap transition-all duration-150 -mb-px',
                activeTab === key ? 'border-primary-600 text-primary-600' : 'border-transparent text-slate-500 hover:text-slate-700'
              )}>
              <Icon size={15} />
              {label}
              {!loading && count > 0 && (
                <span className={clsx('badge text-xs', activeTab === key ? 'bg-primary-50 text-primary-700 border-primary-100' : 'badge-slate')}>
                  {count}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* Content */}
      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[...Array(6)].map((_, i) => <div key={i} className="card h-40 animate-skeleton bg-slate-200/60" />)}
        </div>
      ) : activeItems.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {activeItems.map((item, i) => (
            <motion.div key={i} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }}>
              <CardComponent item={item} />
            </motion.div>
          ))}
        </div>
      ) : (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <div className="w-14 h-14 rounded-2xl bg-slate-100 flex items-center justify-center mb-4">
            <Sparkles size={24} className="text-slate-400" />
          </div>
          <p className="font-medium text-slate-700">No {activeTab} yet</p>
          <p className="text-sm text-slate-400 mt-1">Complete your profile and run a skill gap analysis first.</p>
        </div>
      )}
    </div>
  );
}
