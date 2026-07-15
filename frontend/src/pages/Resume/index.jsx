import React, { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDropzone } from 'react-dropzone';
import toast from 'react-hot-toast';
import { Upload, FileText, CheckCircle2, Trash2, Loader2, Tag, Sparkles } from 'lucide-react';
import { resumeAPI } from '../../services/api';

export default function ResumeUpload() {
  const [uploading, setUploading] = useState(false);
  const [parsed, setParsed] = useState(null);
  const [fileName, setFileName] = useState('');

  const onDrop = useCallback(async (accepted) => {
    const file = accepted[0];
    if (!file) return;
    if (file.size > 10 * 1024 * 1024) { toast.error('File too large. Max 10MB.'); return; }
    setFileName(file.name);
    setUploading(true);
    try {
      const r = await resumeAPI.upload(file);
      setParsed(r.data.parsed);
      toast.success(`Extracted ${r.data.parsed.skills_count} skills!`);
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to parse resume');
    } finally { setUploading(false); }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, accept: { 'application/pdf': ['.pdf'] }, maxFiles: 1
  });

  const handleClear = () => { setParsed(null); setFileName(''); };

  return (
    <div className="animate-fade-in max-w-4xl">
      <div className="mb-8">
        <h1 className="page-title">Resume Parser</h1>
        <p className="text-slate-500 mt-1 text-sm">Upload your resume and let our AI extract your skills automatically.</p>
      </div>

      {/* Dropzone */}
      <div {...getRootProps()} className={`card p-12 flex flex-col items-center text-center cursor-pointer border-2 border-dashed transition-all duration-200 ${
        isDragActive ? 'border-primary-500 bg-primary-50' : 'border-slate-300 hover:border-primary-400 hover:bg-slate-50'
      }`}>
        <input {...getInputProps()} />
        {uploading ? (
          <div className="flex flex-col items-center gap-4">
            <div className="w-16 h-16 rounded-2xl bg-primary-50 flex items-center justify-center">
              <Loader2 size={28} className="text-primary-600 animate-spin" />
            </div>
            <div>
              <p className="font-semibold text-slate-900">Analyzing resume with AI...</p>
              <p className="text-sm text-slate-500 mt-1">Extracting skills, education & experience</p>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-4">
            <div className={`w-16 h-16 rounded-2xl flex items-center justify-center transition-all ${isDragActive ? 'bg-primary-100' : 'bg-slate-100'}`}>
              <Upload size={28} className={isDragActive ? 'text-primary-600' : 'text-slate-500'} />
            </div>
            <div>
              <p className="font-semibold text-slate-900">
                {isDragActive ? 'Drop your PDF here' : 'Drag & drop your resume'}
              </p>
              <p className="text-sm text-slate-500 mt-1">or <span className="text-primary-600 font-medium">browse files</span> · PDF only · Max 10MB</p>
            </div>
          </div>
        )}
      </div>

      {/* Results */}
      <AnimatePresence>
        {parsed && (
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="mt-6 space-y-4">
            {/* Header */}
            <div className="card p-5 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-green-50 flex items-center justify-center">
                  <CheckCircle2 size={20} className="text-green-600" />
                </div>
                <div>
                  <p className="font-semibold text-slate-900">{fileName}</p>
                  <p className="text-sm text-slate-500">{parsed.skills_count} skills extracted</p>
                </div>
              </div>
              <button onClick={handleClear} className="btn-ghost text-slate-500 hover:text-red-600">
                <Trash2 size={16} /> Clear
              </button>
            </div>

            {/* Skills */}
            <div className="card p-6">
              <div className="flex items-center gap-2 mb-4">
                <Sparkles size={18} className="text-primary-600" />
                <h3 className="font-semibold text-slate-900">Detected Skills ({parsed.skills_count})</h3>
              </div>
              <div className="flex flex-wrap gap-2">
                {parsed.skills.map((skill, i) => (
                  <span key={i} className="badge-blue py-1 px-3 text-sm">{skill}</span>
                ))}
              </div>
            </div>

            {/* Education */}
            {parsed.education?.length > 0 && (
              <div className="card p-6">
                <h3 className="font-semibold text-slate-900 mb-3">Education</h3>
                {parsed.education.map((e, i) => (
                  <div key={i} className="text-sm text-slate-700 py-2 border-b border-slate-100 last:border-0">{e}</div>
                ))}
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
