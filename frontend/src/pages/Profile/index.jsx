import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { useForm, Controller } from 'react-hook-form';
import { Autocomplete } from '@mui/material';
import toast from 'react-hot-toast';
import { Save, User, BookOpen, Code2, Link, Loader2 } from 'lucide-react';
import { profileAPI } from '../../services/api';

const SKILL_OPTIONS = [
  'Python','JavaScript','TypeScript','Java','C++','C#','Go','Rust','Swift','Kotlin',
  'React','Vue.js','Angular','Next.js','Node.js','Django','FastAPI','Spring Boot','Flutter',
  'SQL','PostgreSQL','MongoDB','Redis','MySQL','Firebase',
  'Docker','Kubernetes','AWS','Azure','GCP','Terraform','Linux','Git','CI/CD',
  'Machine Learning','Deep Learning','NLP','TensorFlow','PyTorch','Scikit-learn','Pandas',
  'Figma','HTML','CSS','Tailwind CSS','GraphQL','REST API'
];

const Section = ({ title, icon: Icon, children }) => (
  <div className="card p-6">
    <div className="flex items-center gap-2 mb-5 pb-4 border-b border-slate-100">
      <div className="w-8 h-8 rounded-lg bg-primary-50 flex items-center justify-center">
        <Icon size={16} className="text-primary-600" />
      </div>
      <h2 className="font-semibold text-slate-900">{title}</h2>
    </div>
    {children}
  </div>
);

const Field = ({ label, children }) => (
  <div>
    <label className="label">{label}</label>
    {children}
  </div>
);

export default function Profile() {
  const [loading, setLoading] = useState(true);
  const { control, handleSubmit, register, reset, formState: { isSubmitting } } = useForm();

  useEffect(() => {
    profileAPI.get()
      .then(r => { if (r.data.profile) reset(r.data.profile); })
      .catch(() => toast.error('Failed to load profile'))
      .finally(() => setLoading(false));
  }, [reset]);

  const onSubmit = async (data) => {
    try {
      await profileAPI.update(data);
      toast.success('Profile saved successfully!');
    } catch { toast.error('Failed to save profile'); }
  };

  if (loading) return (
    <div className="space-y-6 animate-fade-in">
      {[...Array(3)].map((_, i) => <div key={i} className="card p-6 h-48 animate-skeleton bg-slate-200/60" />)}
    </div>
  );

  return (
    <div className="animate-fade-in max-w-4xl">
      <div className="mb-8">
        <h1 className="page-title">My Profile</h1>
        <p className="text-slate-500 mt-1 text-sm">Manage your academic information and career preferences.</p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <Section title="Personal Information" icon={User}>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Field label="Full Name">
              <input {...register('name')} className="input" placeholder="Your full name" />
            </Field>
            <Field label="Phone Number">
              <input {...register('phone')} className="input" placeholder="+91 9876543210" />
            </Field>
            <Field label="Bio">
              <textarea {...register('bio')} className="input resize-none h-20" placeholder="Tell us about yourself..." />
            </Field>
          </div>
        </Section>

        <Section title="Academic Information" icon={BookOpen}>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Field label="College / University">
              <input {...register('college')} className="input" placeholder="College name" />
            </Field>
            <Field label="Branch / Major">
              <input {...register('branch')} className="input" placeholder="e.g. Computer Science" />
            </Field>
            <Field label="Semester">
              <input {...register('semester')} type="number" min={1} max={8} className="input" placeholder="e.g. 6" />
            </Field>
            <Field label="CGPA">
              <input {...register('cgpa')} type="number" step={0.1} min={0} max={10} className="input" placeholder="e.g. 8.5" />
            </Field>
            <Field label="Career Goal">
              <input {...register('career_goal')} className="input" placeholder="e.g. Full Stack Developer" />
            </Field>
          </div>
        </Section>

        <Section title="Technical Skills" icon={Code2}>
          <div className="grid grid-cols-1 gap-4">
            {[
              { field: 'programming_languages', label: 'Programming Languages', placeholder: 'Add language...' },
              { field: 'frameworks', label: 'Frameworks & Libraries', placeholder: 'Add framework...' },
              { field: 'databases', label: 'Databases', placeholder: 'Add database...' },
              { field: 'cloud_skills', label: 'Cloud & DevOps', placeholder: 'Add skill...' },
              { field: 'soft_skills', label: 'Soft Skills', placeholder: 'Add soft skill...' },
            ].map(({ field, label, placeholder }) => (
              <Field key={field} label={label}>
                <Controller name={field} control={control} defaultValue={[]} render={({ field: f }) => (
                  <Autocomplete
                    multiple freeSolo
                    options={SKILL_OPTIONS}
                    value={f.value || []}
                    onChange={(_, val) => f.onChange(val)}
                    renderInput={(params) => (
                      <div ref={params.InputProps.ref}>
                        <input {...params.inputProps} className="input" placeholder={placeholder} />
                      </div>
                    )}
                    renderTags={(val, getTagProps) => (
                      <div className="flex flex-wrap gap-2 pt-2">
                        {val.map((option, idx) => {
                          const { key, onDelete, ...tagProps } = getTagProps({ index: idx });
                          return (
                            <span key={key} className="badge-blue gap-1" {...tagProps}>
                              {option}
                              <button onClick={onDelete} className="text-blue-400 hover:text-blue-600 leading-none text-base">×</button>
                            </span>
                          );
                        })}
                      </div>
                    )}
                  />
                )} />
              </Field>
            ))}
          </div>
        </Section>

        <Section title="Links & Portfolio" icon={Link}>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <Field label="GitHub">
              <input {...register('github')} className="input" placeholder="https://github.com/..." />
            </Field>
            <Field label="LinkedIn">
              <input {...register('linkedin')} className="input" placeholder="https://linkedin.com/in/..." />
            </Field>
            <Field label="Portfolio">
              <input {...register('portfolio')} className="input" placeholder="https://myportfolio.com" />
            </Field>
          </div>
        </Section>

        <div className="flex justify-end">
          <button type="submit" disabled={isSubmitting} className="btn-primary px-6 py-3">
            {isSubmitting ? <Loader2 size={16} className="animate-spin" /> : <Save size={16} />}
            Save Profile
          </button>
        </div>
      </form>
    </div>
  );
}
