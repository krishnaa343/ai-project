import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Sparkles, AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';
import api from '../services/api';

const STAGES = [
  { key: 'init',        label: 'Understanding your business idea',            pct: 15 },
  { key: 'market',      label: 'Analysing the target market',                 pct: 35 },
  { key: 'competitor',  label: 'Identifying competitors',                     pct: 55 },
  { key: 'financial',   label: 'Evaluating financial feasibility',            pct: 75 },
  { key: 'operational', label: 'Checking operational requirements',           pct: 90 },
  { key: 'synthesis',   label: 'Validating findings and preparing your report', pct: 98 },
  { key: 'done',        label: 'Your report is ready',                        pct: 100 },
];

function formatCustomerError(err, isCreationPhase) {
  if (!err) return 'Your investigation could not be completed. Your investigation details have been saved where possible.';
  const rawDetail = (err?.response?.data?.detail || err?.message || '').toLowerCase();
  if (!err.response || err.code === 'ECONNABORTED' || rawDetail.includes('network') || rawDetail.includes('timeout')) {
    return 'Connection lost. Please check your internet connection and retry.';
  }
  if (isCreationPhase || rawDetail.includes('create') || rawDetail.includes('validation') || err?.response?.status === 422) {
    return 'Unable to create your investigation. Please try again.';
  }
  if (err?.response?.status === 503 || rawDetail.includes('gemini') || rawDetail.includes('ai') || rawDetail.includes('model') || rawDetail.includes('quota') || rawDetail.includes('overloaded')) {
    return 'AI analysis is temporarily unavailable. Please check the system status or try again.';
  }
  if (rawDetail.includes('tavily') || rawDetail.includes('search') || rawDetail.includes('research')) {
    return 'Live research could not be completed. Some findings may be unavailable.';
  }
  return 'Your investigation could not be completed. Your investigation details have been saved where possible.';
}

const CATEGORIES = [
  'Food & Beverage / Café / Specialty Coffee',
  'Food & Beverage / Restaurant',
  'Food & Beverage / Bakery & Confectionery',
  'Retail / E-commerce',
  'Technology & SaaS',
  'Health & Fitness',
  'Education & EdTech',
  'Professional Services',
  'Hospitality & Tourism',
  'Real Estate',
  'Manufacturing',
  'Other',
];

export default function NewInvestigationPage() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    idea_name: '',
    description: '',
    target_location: '',
    available_investment: 50000,
    business_category: 'Technology & SaaS',
    expected_scale: 'SMALL',
    target_audience: '',
  });

  const [phase, setPhase] = useState('form'); // 'form' | 'running' | 'error'
  const [stageIdx, setStageIdx] = useState(0);
  const [error, setError] = useState(null);
  const [submitted, setSubmitted] = useState(false);
  const [createdInvestigationId, setCreatedInvestigationId] = useState(null);

  const advanceStage = (idx) => {
    setStageIdx(idx);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitted) return;
    setSubmitted(true);
    setError(null);
    setPhase('running');
    setStageIdx(0);

    let investigationId = null;
    let isCreating = true;
    let stageTimer = null;

    try {
      // Stage 0 – create investigation
      advanceStage(0);
      const createRes = await api.post('/investigations', {
        ...formData,
        available_investment: parseFloat(formData.available_investment),
      });
      investigationId = createRes?.data?.investigation_id;
      if (!investigationId) {
        throw new Error('Unable to create your investigation. Please try again.');
      }
      setCreatedInvestigationId(investigationId);
      isCreating = false;

      // Stage 1 – start orchestration (this triggers all 4 agents via LangGraph)
      advanceStage(1);

      // Simulate stage progression during orchestration (real work happens server-side)
      stageTimer = setInterval(() => {
        setStageIdx((prev) => {
          if (prev < STAGES.length - 2) return prev + 1;
          return prev;
        });
      }, 7000);

      await api.post(`/investigations/${investigationId}/orchestrate/run`, {}, {
        timeout: 300000, // 5 minute timeout for full orchestration
      });

      if (stageTimer) clearInterval(stageTimer);
      advanceStage(STAGES.length - 1); // 'done'

      // Brief pause to show completion state
      await new Promise((r) => setTimeout(r, 1200));

      navigate(`/investigations/${investigationId}`);
    } catch (err) {
      if (stageTimer) clearInterval(stageTimer);
      const friendlyMessage = formatCustomerError(err, isCreating);
      setError(friendlyMessage);
      setSubmitted(false);

      if (investigationId) {
        setPhase('error');
      } else {
        setPhase('form');
      }
    }
  };

  const currentStage = STAGES[Math.min(stageIdx, STAGES.length - 1)];

  if (phase === 'error') {
    return (
      <div className="min-h-[70vh] flex items-center justify-center p-6">
        <div className="max-w-md w-full bg-nexus-card border border-nexus-border rounded-xl p-8 shadow-sm text-center space-y-5">
          <div className="w-12 h-12 rounded-full bg-amber-50 border border-amber-200 text-amber-600 flex items-center justify-center mx-auto">
            <AlertCircle size={24} />
          </div>

          <div className="space-y-2">
            <h2 className="text-base font-bold text-nexus-primary tracking-tight">
              Investigation Notice
            </h2>
            <p className="text-xs text-nexus-secondary leading-relaxed">
              {error}
            </p>
          </div>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-2">
            {createdInvestigationId && (
              <button
                onClick={() => navigate(`/investigations/${createdInvestigationId}`)}
                className="w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-4 py-2 bg-nexus-primary text-white text-xs font-semibold rounded-lg hover:bg-black transition-colors"
              >
                View Saved Investigation
              </button>
            )}
            <button
              onClick={() => { setPhase('form'); setError(null); }}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-4 py-2 bg-nexus-card border border-nexus-border text-nexus-primary text-xs font-semibold rounded-lg hover:bg-nexus-bg transition-colors"
            >
              Back to Form
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (phase === 'running') {
    return (
      <div className="min-h-[80vh] flex items-center justify-center">
        <div className="max-w-lg w-full mx-auto px-6">
          <div className="bg-nexus-card border border-nexus-border rounded-xl p-10 shadow-lg text-center space-y-8">
            {/* Animated Logo */}
            <div className="relative mx-auto w-20 h-20">
              <div className="absolute inset-0 rounded-full border-4 border-nexus-primary/20 animate-ping" />
              <div className="absolute inset-2 rounded-full border-4 border-nexus-primary/30 animate-ping animation-delay-150" />
              <div className="relative w-full h-full rounded-full bg-nexus-primary flex items-center justify-center">
                <Sparkles size={28} className="text-nexus-accent" />
              </div>
            </div>

            <div>
              <h2 className="text-xl font-bold text-nexus-primary tracking-tight">
                Analysing {formData.idea_name}
              </h2>
              <p className="text-sm text-nexus-secondary mt-2">
                Our specialist analysts are evaluating your business from every angle.
              </p>
            </div>

            {/* Progress bar */}
            <div className="space-y-3">
              <div className="relative h-2 bg-nexus-bg rounded-full overflow-hidden border border-nexus-border">
                <div
                  className="absolute left-0 top-0 h-full bg-nexus-primary rounded-full transition-all duration-1000 ease-out"
                  style={{ width: `${currentStage.pct}%` }}
                />
              </div>
              <div className="flex items-center justify-center gap-2 text-sm font-medium text-nexus-primary">
                {currentStage.key === 'done' ? (
                  <CheckCircle2 size={16} className="text-emerald-600" />
                ) : (
                  <Loader2 size={16} className="animate-spin text-nexus-accent" />
                )}
                {currentStage.label}
              </div>
            </div>

            {/* Stage steps list */}
            <div className="space-y-2 text-left">
              {STAGES.slice(0, -1).map((stage, idx) => {
                const done = idx < stageIdx;
                const active = idx === stageIdx;
                return (
                  <div
                    key={stage.key}
                    className={`flex items-center gap-3 text-xs py-1.5 px-3 rounded transition-all ${
                      active
                        ? 'bg-nexus-primary/5 border border-nexus-primary/20 text-nexus-primary font-semibold'
                        : done
                        ? 'text-nexus-secondary'
                        : 'text-nexus-secondary/50'
                    }`}
                  >
                    {done ? (
                      <CheckCircle2 size={13} className="text-emerald-500 flex-shrink-0" />
                    ) : active ? (
                      <Loader2 size={13} className="animate-spin text-nexus-accent flex-shrink-0" />
                    ) : (
                      <div className="w-3 h-3 rounded-full border border-nexus-border flex-shrink-0" />
                    )}
                    {stage.label}
                  </div>
                );
              })}
            </div>

            <p className="text-xs text-nexus-secondary">
              This typically takes 1–3 minutes. Please keep this tab open.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <button
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-1.5 text-xs text-nexus-secondary hover:text-nexus-primary transition-colors"
      >
        <ArrowLeft size={14} />
        Back
      </button>

      <div>
        <h1 className="text-2xl font-bold text-nexus-primary tracking-tight flex items-center gap-2">
          <Sparkles size={22} className="text-nexus-accent" />
          Analyse My Business
        </h1>
        <p className="text-sm text-nexus-secondary mt-1">
          Enter your business details and NEXUS will run a full market, competitor, financial, and operational analysis automatically.
        </p>
      </div>

      {error && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-xs text-red-700 flex items-start gap-2">
          <AlertCircle size={14} className="flex-shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="bg-nexus-card border border-nexus-border rounded-xl p-6 space-y-5 shadow-sm">
        {/* Business Name */}
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1.5">
            Business Name *
          </label>
          <input
            type="text"
            required
            placeholder="e.g. Urban Brew, TechFlow, GreenLeaf"
            value={formData.idea_name}
            onChange={(e) => setFormData({ ...formData, idea_name: e.target.value })}
            className="w-full text-sm px-3 py-2.5 border border-nexus-border rounded-lg focus:outline-none focus:border-nexus-primary bg-nexus-bg transition-colors"
          />
        </div>

        {/* Description */}
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1.5">
            Business Description *
          </label>
          <textarea
            required
            rows={4}
            placeholder="Describe what your business does, who it serves, and what makes it unique..."
            value={formData.description}
            onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            className="w-full text-sm px-3 py-2.5 border border-nexus-border rounded-lg focus:outline-none focus:border-nexus-primary bg-nexus-bg transition-colors resize-none"
          />
        </div>

        {/* Location + Investment */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1.5">
              Location *
            </label>
            <input
              type="text"
              required
              placeholder="e.g. Jaipur, Rajasthan, India"
              value={formData.target_location}
              onChange={(e) => setFormData({ ...formData, target_location: e.target.value })}
              className="w-full text-sm px-3 py-2.5 border border-nexus-border rounded-lg focus:outline-none focus:border-nexus-primary bg-nexus-bg transition-colors"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1.5">
              Investment Budget (USD) *
            </label>
            <input
              type="number"
              min="1000"
              step="1000"
              required
              value={formData.available_investment}
              onChange={(e) => setFormData({ ...formData, available_investment: e.target.value })}
              className="w-full text-sm px-3 py-2.5 border border-nexus-border rounded-lg focus:outline-none focus:border-nexus-primary bg-nexus-bg transition-colors"
            />
          </div>
        </div>

        {/* Category + Scale */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1.5">
              Business Category
            </label>
            <select
              value={formData.business_category}
              onChange={(e) => setFormData({ ...formData, business_category: e.target.value })}
              className="w-full text-sm px-3 py-2.5 border border-nexus-border rounded-lg focus:outline-none focus:border-nexus-primary bg-nexus-bg transition-colors"
            >
              {CATEGORIES.map((cat) => (
                <option key={cat} value={cat}>{cat}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1.5">
              Business Scale
            </label>
            <select
              value={formData.expected_scale}
              onChange={(e) => setFormData({ ...formData, expected_scale: e.target.value })}
              className="w-full text-sm px-3 py-2.5 border border-nexus-border rounded-lg focus:outline-none focus:border-nexus-primary bg-nexus-bg transition-colors"
            >
              <option value="MICRO">Micro (1–3 people, side project)</option>
              <option value="SMALL">Small (Bootstrap / seed stage)</option>
              <option value="MEDIUM">Medium (growth stage)</option>
              <option value="LARGE">Large (enterprise)</option>
            </select>
          </div>
        </div>

        {/* Target Audience */}
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1.5">
            Target Customers <span className="font-normal text-nexus-secondary">(optional)</span>
          </label>
          <input
            type="text"
            placeholder="e.g. Students, freelancers, remote workers aged 20–35"
            value={formData.target_audience}
            onChange={(e) => setFormData({ ...formData, target_audience: e.target.value })}
            className="w-full text-sm px-3 py-2.5 border border-nexus-border rounded-lg focus:outline-none focus:border-nexus-primary bg-nexus-bg transition-colors"
          />
        </div>

        {/* What NEXUS will do */}
        <div className="p-4 bg-nexus-bg border border-nexus-border rounded-lg space-y-2">
          <p className="text-xs font-semibold text-nexus-primary uppercase tracking-wider">What NEXUS will analyse</p>
          <div className="grid grid-cols-2 gap-1.5">
            {[
              '📊 Market size & customer segments',
              '🏆 Real local competitors',
              '💰 Financial feasibility & ROI',
              '📋 Licences & regulatory requirements',
            ].map((item) => (
              <div key={item} className="text-xs text-nexus-secondary flex items-start gap-1.5">
                <span>{item}</span>
              </div>
            ))}
          </div>
        </div>

        <button
          type="submit"
          disabled={submitted}
          className="w-full py-3 px-4 bg-nexus-primary text-white text-sm font-bold rounded-lg hover:bg-black transition-colors disabled:opacity-60 disabled:cursor-not-allowed flex items-center justify-center gap-2 shadow-sm"
        >
          <Sparkles size={16} />
          Analyse My Business
        </button>
      </form>
    </div>
  );
}
