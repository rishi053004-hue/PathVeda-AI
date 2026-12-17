import React, { useState } from 'react';
import {
  Upload,
  FileText,
  Sparkles,
  CheckCircle2,
  Lightbulb,
  Wand2,
} from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

const SAMPLE_RESUME = `RISHI CHOUBEY
Bhopal, M.P. | rishi@lnct.ac.in | github.com/rishichoubey | linkedin.com/in/rishichoubey

EDUCATION
B.Tech in Computer Science & Engineering (AI & ML), LNCT Bhopal (2023 - 2027) | CGPA: 8.6/10

TECHNICAL SKILLS
Languages: Python, JavaScript, SQL, C++
AI & Data: Machine Learning, Scikit-learn, Pandas, NumPy, NLP, Deep Learning
Web & Cloud: React, Node.js, Express.js, MongoDB, Tailwind CSS, Docker, Git & GitHub

PROJECTS
1. AI Career Guidance & Recommendation System (MERN + NLP): Built a hybrid TF-IDF & Cosine Similarity career engine achieving 94% role relevance across 12+ tech roles.
2. Smart Crop Advisory Dashboard: Trained Random Forest classifier on climate datasets (91% accuracy) and deployed REST APIs.
`;

export default function ResumeAnalyzerPage() {
  const { profile, refreshProfile } = useAuth();
  const [file, setFile] = useState(null);
  const [rawText, setRawText] = useState('');
  const [autoSync, setAutoSync] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState('');

  const summary = profile?.resumeSummary;

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError('');
    setAnalyzing(true);
    try {
      const formData = new FormData();
      if (file) {
        formData.append('resume', file);
      } else {
        formData.append('rawText', rawText);
      }
      formData.append('autoSync', String(autoSync));

      await api.post('/students/me/resume', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      await refreshProfile();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to parse resume.');
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">NLP Resume Upload & ATS Analyzer</h2>
        <p className="text-sm text-slate-500">
          Upload a PDF, DOCX, or TXT resume (or paste resume text) to extract normalized skills, calculate an ATS score, and sync with your ML profile.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Upload Form */}
        <form onSubmit={handleAnalyze} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-5">
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              Upload Resume File (PDF / DOCX / TXT)
            </label>
            <label className="mt-2 flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 p-6 text-center transition hover:border-indigo-400 hover:bg-indigo-50/40">
              <Upload className="h-8 w-8 text-indigo-600" />
              <span className="mt-2 text-sm font-semibold text-slate-800">
                {file ? file.name : 'Click to choose PDF, DOCX, or TXT'}
              </span>
              <span className="mt-1 text-xs text-slate-500">Max 5 MB • Processed securely in memory</span>
              <input
                type="file"
                accept=".pdf,.docx,.txt,.md"
                className="hidden"
                onChange={(e) => {
                  setFile(e.target.files?.[0] || null);
                  setError('');
                }}
              />
            </label>
            {file && (
              <button
                type="button"
                onClick={() => setFile(null)}
                className="mt-2 text-xs font-semibold text-rose-600 hover:underline"
              >
                Clear selected file
              </button>
            )}
          </div>

          <div className="relative flex items-center py-1">
            <div className="flex-grow border-t border-slate-200" />
            <span className="mx-3 text-[11px] font-bold uppercase text-slate-400">OR PASTE RESUME TEXT</span>
            <div className="flex-grow border-t border-slate-200" />
          </div>

          <div>
            <div className="flex items-center justify-between">
              <label className="text-xs font-bold uppercase tracking-wider text-slate-600">Resume Text</label>
              <button
                type="button"
                onClick={() => {
                  setFile(null);
                  setRawText(SAMPLE_RESUME);
                }}
                className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:underline"
              >
                <Wand2 className="h-3.5 w-3.5" />
                Load Sample AIML Resume
              </button>
            </div>
            <textarea
              rows={7}
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
              placeholder="Paste your resume text here if not uploading a file..."
              className="mt-2 w-full rounded-xl border border-slate-300 p-3 text-xs font-mono outline-none focus:border-indigo-500"
            />
          </div>

          <label className="flex items-center gap-2.5 text-xs font-semibold text-slate-700">
            <input
              type="checkbox"
              checked={autoSync}
              onChange={(e) => setAutoSync(e.target.checked)}
              className="h-4 w-4 accent-indigo-600"
            />
            Automatically sync extracted skills into my Career Profile
          </label>

          {error && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-semibold text-rose-700">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={analyzing || (!file && rawText.trim().length < 20)}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-bold text-white shadow-lg shadow-indigo-600/20 transition hover:bg-indigo-700 disabled:opacity-50"
          >
            <Sparkles className="h-4 w-4" />
            {analyzing ? 'Extracting Entities & Scoring ATS...' : 'Analyze Resume Now'}
          </button>
        </form>

        {/* Results Panel */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          {summary?.atsScore ? (
            <div className="space-y-5">
              <div className="flex items-center justify-between border-b border-slate-100 pb-4">
                <div>
                  <span className="text-xs font-semibold uppercase text-slate-400">Latest Analysis</span>
                  <h3 className="text-lg font-bold text-slate-900">{summary.fileName}</h3>
                  <p className="text-xs text-slate-500">
                    Education: {summary.educationDetected} • {summary.wordCount} words
                  </p>
                </div>
                <div className="rounded-2xl bg-gradient-to-br from-indigo-600 to-violet-600 px-5 py-3 text-center text-white shadow">
                  <p className="text-2xl font-extrabold">{summary.atsScore}/100</p>
                  <p className="text-[10px] font-bold uppercase tracking-wider text-indigo-100">ATS Score</p>
                </div>
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-600">
                  Extracted & Normalized Skills ({summary.extractedSkills?.length || 0})
                </h4>
                <div className="mt-2.5 flex flex-wrap gap-2">
                  {(summary.extractedSkills || []).map((skill) => (
                    <span
                      key={skill}
                      className="inline-flex items-center gap-1 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-800"
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <h4 className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-600">
                  <Lightbulb className="h-4 w-4 text-amber-500" />
                  ATS Improvement Recommendations
                </h4>
                <ul className="mt-2.5 space-y-2">
                  {(summary.suggestions || []).map((tip, i) => (
                    <li key={i} className="rounded-xl border border-amber-200 bg-amber-50/70 px-3.5 py-2.5 text-xs text-amber-950">
                      {tip}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ) : (
            <div className="flex h-full flex-col items-center justify-center py-16 text-center">
              <FileText className="h-12 w-12 text-slate-300" />
              <h3 className="mt-3 text-base font-bold text-slate-800">No Resume Analyzed Yet</h3>
              <p className="mt-1 max-w-xs text-xs text-slate-500">
                Upload a resume or click &quot;Load Sample AIML Resume&quot; to see instant NLP entity extraction and ATS scoring.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
