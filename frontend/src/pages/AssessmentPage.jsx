import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ClipboardCheck,
  Sparkles,
  CheckCircle2,
  XCircle,
  Search,
  Brain,
  Trophy,
} from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function AssessmentPage() {
  const { profile, refreshProfile } = useAuth();
  const navigate = useNavigate();

  const [tab, setTab] = useState('assessment');
  const [taxonomy, setTaxonomy] = useState({ skills: [], interests: [], quizQuestions: [] });
  const [skillSearch, setSkillSearch] = useState('');
  const [selectedSkills, setSelectedSkills] = useState([]);
  const [selectedInterests, setSelectedInterests] = useState([]);
  const [aptitude, setAptitude] = useState({
    analytical: 75,
    coding: 75,
    systemDesign: 65,
    communication: 78,
    mathStats: 70,
  });
  const [careerGoals, setCareerGoals] = useState('');
  const [submitting, setSubmitting] = useState(false);

  // Quiz state
  const [quizAnswers, setQuizAnswers] = useState({});
  const [quizResult, setQuizResult] = useState(null);
  const [quizSubmitting, setQuizSubmitting] = useState(false);

  useEffect(() => {
    api.get('/assessments/taxonomy').then(({ data }) => setTaxonomy(data));
  }, []);

  useEffect(() => {
    if (profile) {
      setSelectedSkills((profile.skills || []).map((s) => ({ name: s.name, proficiency: s.proficiency })));
      setSelectedInterests(profile.interests || []);
      if (profile.aptitudeScores) {
        setAptitude({
          analytical: profile.aptitudeScores.analytical ?? 75,
          coding: profile.aptitudeScores.coding ?? 75,
          systemDesign: profile.aptitudeScores.systemDesign ?? 65,
          communication: profile.aptitudeScores.communication ?? 78,
          mathStats: profile.aptitudeScores.mathStats ?? 70,
        });
      }
      setCareerGoals(profile.careerGoals || '');
    }
  }, [profile]);

  const toggleSkill = (skillName) => {
    setSelectedSkills((prev) => {
      const exists = prev.find((s) => s.name === skillName);
      if (exists) return prev.filter((s) => s.name !== skillName);
      return [...prev, { name: skillName, proficiency: 3 }];
    });
  };

  const setSkillProficiency = (skillName, prof) => {
    setSelectedSkills((prev) =>
      prev.map((s) => (s.name === skillName ? { ...s, proficiency: prof } : s))
    );
  };

  const toggleInterest = (interest) => {
    setSelectedInterests((prev) =>
      prev.includes(interest) ? prev.filter((i) => i !== interest) : [...prev, interest]
    );
  };

  const handleAssessmentSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await api.post('/assessments', {
        domainFocus: selectedInterests[0] || 'Multi-Domain',
        skillRatings: selectedSkills,
        interests: selectedInterests,
        aptitudeScores: aptitude,
        careerGoals,
      });
      await refreshProfile();
      navigate('/recommendations');
    } finally {
      setSubmitting(false);
    }
  };

  const handleQuizSubmit = async (e) => {
    e.preventDefault();
    setQuizSubmitting(true);
    try {
      const { data } = await api.post('/assessments/quiz', { responses: quizAnswers });
      setQuizResult(data);
      await refreshProfile();
    } finally {
      setQuizSubmitting(false);
    }
  };

  const filteredSkills = taxonomy.skills.filter((s) =>
    s.name.toLowerCase().includes(skillSearch.toLowerCase()) ||
    s.category.toLowerCase().includes(skillSearch.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Skill Assessment & Technical Quiz</h2>
          <p className="text-sm text-slate-500">
            Rate your skills and aptitude or verify your knowledge via the technical quiz to power the ML engine.
          </p>
        </div>

        <div className="inline-flex rounded-xl bg-slate-200/80 p-1">
          <button
            onClick={() => setTab('assessment')}
            className={`rounded-lg px-4 py-2 text-xs font-semibold transition ${
              tab === 'assessment' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'
            }`}
          >
            Profile & Skill Assessment
          </button>
          <button
            onClick={() => setTab('quiz')}
            className={`rounded-lg px-4 py-2 text-xs font-semibold transition ${
              tab === 'quiz' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'
            }`}
          >
            Technical Verification Quiz
          </button>
        </div>
      </div>

      {tab === 'assessment' ? (
        <form onSubmit={handleAssessmentSubmit} className="space-y-6">
          {/* Skills Picker & Proficiency */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h3 className="text-base font-bold text-slate-900">1. Select Your Technical & Soft Skills</h3>
                <p className="text-xs text-slate-500">Click skills to add, then set proficiency (1 = Beginner, 5 = Expert).</p>
              </div>
              <div className="relative w-full sm:w-64">
                <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  type="text"
                  value={skillSearch}
                  onChange={(e) => setSkillSearch(e.target.value)}
                  placeholder="Search Python, React, SQL..."
                  className="w-full rounded-xl border border-slate-300 py-2 pl-9 pr-3 text-xs outline-none focus:border-indigo-500"
                />
              </div>
            </div>

            <div className="mt-4 flex max-h-56 flex-wrap gap-2 overflow-y-auto rounded-xl border border-slate-100 bg-slate-50 p-3">
              {filteredSkills.map((sk) => {
                const active = selectedSkills.some((s) => s.name === sk.name);
                return (
                  <button
                    key={sk.name}
                    type="button"
                    onClick={() => toggleSkill(sk.name)}
                    className={`rounded-full px-3 py-1.5 text-xs font-semibold transition ${
                      active
                        ? 'bg-indigo-600 text-white shadow-sm'
                        : 'border border-slate-200 bg-white text-slate-700 hover:border-indigo-300'
                    }`}
                  >
                    {sk.name}
                  </button>
                );
              })}
            </div>

            {selectedSkills.length > 0 && (
              <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {selectedSkills.map((s) => (
                  <div key={s.name} className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5">
                    <span className="text-xs font-bold text-slate-800">{s.name}</span>
                    <div className="flex items-center gap-1">
                      {[1, 2, 3, 4, 5].map((lvl) => (
                        <button
                          key={lvl}
                          type="button"
                          onClick={() => setSkillProficiency(s.name, lvl)}
                          className={`h-6 w-6 rounded-md text-[11px] font-bold transition ${
                            s.proficiency >= lvl
                              ? 'bg-indigo-600 text-white'
                              : 'bg-slate-200 text-slate-500 hover:bg-slate-300'
                          }`}
                        >
                          {lvl}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Interests & Domains */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="text-base font-bold text-slate-900">2. Career Interests & Preferred Domains</h3>
            <p className="text-xs text-slate-500">Select the domains that excite you most.</p>
            <div className="mt-4 flex flex-wrap gap-2.5">
              {taxonomy.interests.map((interest) => {
                const active = selectedInterests.includes(interest);
                return (
                  <button
                    key={interest}
                    type="button"
                    onClick={() => toggleInterest(interest)}
                    className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                      active
                        ? 'bg-violet-600 text-white shadow-sm'
                        : 'border border-slate-200 bg-slate-50 text-slate-700 hover:border-violet-300'
                    }`}
                  >
                    {interest}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Aptitude & Career Goals */}
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="text-base font-bold text-slate-900">3. Self-Rated Aptitude Metrics</h3>
              <div className="mt-4 space-y-4">
                {[
                  { key: 'analytical', label: 'Analytical Problem Solving' },
                  { key: 'coding', label: 'Programming & Implementation' },
                  { key: 'systemDesign', label: 'Architecture & System Design' },
                  { key: 'communication', label: 'Communication & Teamwork' },
                  { key: 'mathStats', label: 'Mathematics & Statistics' },
                ].map((item) => (
                  <div key={item.key}>
                    <div className="flex justify-between text-xs font-semibold text-slate-700">
                      <span>{item.label}</span>
                      <span className="text-indigo-600">{aptitude[item.key]}%</span>
                    </div>
                    <input
                      type="range"
                      min="20"
                      max="100"
                      value={aptitude[item.key]}
                      onChange={(e) => setAptitude({ ...aptitude, [item.key]: Number(e.target.value) })}
                      className="mt-1.5 w-full accent-indigo-600"
                    />
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm flex flex-col justify-between">
              <div>
                <h3 className="text-base font-bold text-slate-900">4. Career Goals & Focus</h3>
                <p className="mt-1 text-xs text-slate-500">
                  Our TF-IDF NLP vectorizer analyses this statement alongside your skills to personalize career matching.
                </p>
                <textarea
                  rows={6}
                  value={careerGoals}
                  onChange={(e) => setCareerGoals(e.target.value)}
                  placeholder="Describe your target roles, preferred projects, or internships (e.g., I enjoy building ML models in Python and full-stack React dashboards...)"
                  className="mt-3 w-full rounded-xl border border-slate-300 p-3 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
                />
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="mt-4 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-3 text-sm font-bold text-white shadow-lg shadow-indigo-600/25 transition hover:opacity-95 disabled:opacity-60"
              >
                <Sparkles className="h-4 w-4" />
                {submitting ? 'Running Hybrid ML Model...' : 'Save Assessment & Predict Best Careers'}
              </button>
            </div>
          </div>
        </form>
      ) : (
        <div className="space-y-6">
          <div className="rounded-2xl border border-indigo-200 bg-indigo-50 p-5 flex items-center gap-4">
            <Brain className="h-8 w-8 shrink-0 text-indigo-600" />
            <div>
              <h3 className="text-sm font-bold text-indigo-950">Interactive Technical Skill Verifier</h3>
              <p className="text-xs text-indigo-800">
                Correctly answered questions automatically verify and boost that skill&apos;s proficiency in your MongoDB profile!
              </p>
            </div>
          </div>

          {quizResult && (
            <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-5 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Trophy className="h-8 w-8 text-emerald-600" />
                <div>
                  <h4 className="text-base font-bold text-emerald-950">
                    Quiz Score: {quizResult.score} / {quizResult.total} ({quizResult.percentage}%)
                  </h4>
                  <p className="text-xs text-emerald-800">
                    Your verified coding aptitude and matched skills have been updated.
                  </p>
                </div>
              </div>
              <button
                onClick={() => setQuizResult(null)}
                className="rounded-lg bg-white px-3 py-1.5 text-xs font-semibold text-emerald-700 shadow-sm"
              >
                Retake Quiz
              </button>
            </div>
          )}

          <form onSubmit={handleQuizSubmit} className="space-y-4">
            {taxonomy.quizQuestions.map((q, index) => {
              const graded = quizResult?.results?.find((r) => r.id === q.id);
              return (
                <div key={q.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
                  <div className="flex items-center justify-between gap-2">
                    <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-bold text-slate-700">
                      Q{index + 1} • {q.skill} ({q.domain})
                    </span>
                    {graded && (
                      <span className={`inline-flex items-center gap-1 text-xs font-bold ${graded.isCorrect ? 'text-emerald-600' : 'text-rose-600'}`}>
                        {graded.isCorrect ? <CheckCircle2 className="h-4 w-4" /> : <XCircle className="h-4 w-4" />}
                        {graded.isCorrect ? 'Verified (+Skill Boost)' : 'Review Concept'}
                      </span>
                    )}
                  </div>
                  <p className="mt-3 text-sm font-semibold text-slate-900">{q.question}</p>
                  <div className="mt-3 grid gap-2 sm:grid-cols-2">
                    {q.options.map((opt, optIdx) => {
                      const selected = Number(quizAnswers[q.id]) === optIdx;
                      return (
                        <label
                          key={optIdx}
                          className={`flex cursor-pointer items-center gap-2.5 rounded-xl border px-3.5 py-2.5 text-xs font-medium transition ${
                            selected
                              ? 'border-indigo-500 bg-indigo-50 text-indigo-900'
                              : 'border-slate-200 hover:bg-slate-50'
                          }`}
                        >
                          <input
                            type="radio"
                            name={q.id}
                            checked={selected}
                            onChange={() => setQuizAnswers({ ...quizAnswers, [q.id]: optIdx })}
                            className="accent-indigo-600"
                          />
                          <span>{opt}</span>
                        </label>
                      );
                    })}
                  </div>
                  {graded && (
                    <p className="mt-3 rounded-xl bg-slate-50 p-3 text-xs text-slate-700">
                      <span className="font-bold">Explanation:</span> {graded.explanation}
                    </p>
                  )}
                </div>
              );
            })}

            <button
              type="submit"
              disabled={quizSubmitting}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-slate-900 px-5 py-3 text-sm font-bold text-white transition hover:bg-slate-800 disabled:opacity-60"
            >
              <ClipboardCheck className="h-4 w-4" />
              {quizSubmitting ? 'Grading Quiz...' : 'Submit & Verify Technical Skills'}
            </button>
          </form>
        </div>
      )}
    </div>
  );
}
