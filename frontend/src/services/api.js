import axios from 'axios';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

// Request interceptor — attach JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('cp_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Response interceptor — handle 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('cp_token');
      localStorage.removeItem('cp_user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// ─── AUTH ─────────────────────────────────────────────────────────────────────
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  forgotPassword: (email) => api.post('/auth/forgot-password', { email }),
  resetPassword: (data) => api.post('/auth/reset-password', data),
};

// ─── PROFILE ──────────────────────────────────────────────────────────────────
export const profileAPI = {
  get: () => api.get('/profile/me'),
  update: (data) => api.put('/profile/me', data),
  getSkillsSummary: () => api.get('/profile/skills-summary'),
};

// ─── RESUME ───────────────────────────────────────────────────────────────────
export const resumeAPI = {
  upload: (file) => {
    const form = new FormData();
    form.append('file', file);
    return api.post('/resume/upload', form, { headers: { 'Content-Type': 'multipart/form-data' } });
  },
  getParsed: () => api.get('/resume/parsed'),
  delete: () => api.delete('/resume/'),
};

// ─── AI MODULES ───────────────────────────────────────────────────────────────
export const aiAPI = {
  predictCareer: (data) => api.post('/ai/predict-career', data),
  skillGap: (data) => api.post('/ai/skill-gap', data),
  generateRoadmap: (data) => api.post('/ai/generate-roadmap', data),
  getRoadmap: () => api.get('/ai/roadmap'),
  interviewQuestions: (params) => api.get('/ai/interview-questions', { params }),
  placementScore: (data) => api.post('/ai/placement-score', data),
  autoAnalyze: () => api.get('/ai/auto-analyze'),
  getCareers: () => api.get('/ai/careers'),
};

// ─── RECOMMENDATIONS ──────────────────────────────────────────────────────────
export const recommendationsAPI = {
  getAll: () => api.get('/recommendations/all'),
  getCourses: (params) => api.get('/recommendations/courses', { params }),
  getProjects: (params) => api.get('/recommendations/projects', { params }),
  getCertificates: (params) => api.get('/recommendations/certificates', { params }),
};

// ─── ANALYTICS ────────────────────────────────────────────────────────────────
export const analyticsAPI = {
  getDashboard: () => api.get('/analytics/dashboard'),
  getAdminSummary: () => api.get('/analytics/admin/summary'),
};

// ─── ADMIN ────────────────────────────────────────────────────────────────────
export const adminAPI = {
  getUsers: (params) => api.get('/admin/users', { params }),
  deactivateUser: (id) => api.put(`/admin/users/${id}/deactivate`),
  activateUser: (id) => api.put(`/admin/users/${id}/activate`),
  getStats: () => api.get('/admin/stats'),
};

export default api;
