import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Send, AlertCircle, ArrowLeft } from 'lucide-react';
import api from '../services/api';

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

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const res = await api.post('/investigations', {
        ...formData,
        available_investment: parseFloat(formData.available_investment),
      });
      navigate(`/investigations/${res.data.investigation_id}`);
    } catch (err) {
      setError(err.message || 'Failed to initialize investigation');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <button
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-1.5 text-xs text-nexus-secondary hover:text-nexus-primary"
      >
        <ArrowLeft size={14} />
        Back
      </button>

      <div>
        <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">Initiate Opportunity Investigation</h1>
        <p className="text-sm text-nexus-secondary mt-1">
          Provide baseline business parameters. The four specialist agents will independently analyze feasibility.
        </p>
      </div>

      {error && (
        <div className="p-3 bg-red-50 border border-red-200 rounded text-xs text-red-700 flex items-center gap-2">
          <AlertCircle size={14} />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="bg-nexus-card border border-nexus-border rounded p-6 space-y-5">
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1">
            Venture Title *
          </label>
          <input
            type="text"
            required
            placeholder="e.g. B2B Cloud Cost Optimizer"
            value={formData.idea_name}
            onChange={(e) => setFormData({ ...formData, idea_name: e.target.value })}
            className="w-full text-sm px-3 py-2 border border-nexus-border rounded focus:outline-none focus:border-nexus-primary bg-nexus-bg"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1">
            Concept Description *
          </label>
          <textarea
            required
            rows={4}
            placeholder="Describe the product or service, value proposition, and planned delivery model..."
            value={formData.description}
            onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            className="w-full text-sm px-3 py-2 border border-nexus-border rounded focus:outline-none focus:border-nexus-primary bg-nexus-bg"
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1">
              Target Location / Region *
            </label>
            <input
              type="text"
              required
              placeholder="e.g. Austin, Texas or Global"
              value={formData.target_location}
              onChange={(e) => setFormData({ ...formData, target_location: e.target.value })}
              className="w-full text-sm px-3 py-2 border border-nexus-border rounded focus:outline-none focus:border-nexus-primary bg-nexus-bg"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1">
              Available Investment (USD) *
            </label>
            <input
              type="number"
              min="1000"
              step="1000"
              required
              value={formData.available_investment}
              onChange={(e) => setFormData({ ...formData, available_investment: e.target.value })}
              className="w-full text-sm px-3 py-2 border border-nexus-border rounded focus:outline-none focus:border-nexus-primary bg-nexus-bg"
            />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1">
              Business Category
            </label>
            <input
              type="text"
              required
              placeholder="e.g. SaaS, Fintech, Retail"
              value={formData.business_category}
              onChange={(e) => setFormData({ ...formData, business_category: e.target.value })}
              className="w-full text-sm px-3 py-2 border border-nexus-border rounded focus:outline-none focus:border-nexus-primary bg-nexus-bg"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1">
              Expected Scale
            </label>
            <select
              value={formData.expected_scale}
              onChange={(e) => setFormData({ ...formData, expected_scale: e.target.value })}
              className="w-full text-sm px-3 py-2 border border-nexus-border rounded focus:outline-none focus:border-nexus-primary bg-nexus-bg"
            >
              <option value="MICRO">Micro (1-3 people)</option>
              <option value="SMALL">Small (Bootstrap / Seed)</option>
              <option value="MEDIUM">Medium (Growth)</option>
              <option value="LARGE">Large Enterprise</option>
            </select>
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-1">
            Target Audience (Optional)
          </label>
          <input
            type="text"
            placeholder="e.g. Series A/B CTOs and VP Engineering"
            value={formData.target_audience}
            onChange={(e) => setFormData({ ...formData, target_audience: e.target.value })}
            className="w-full text-sm px-3 py-2 border border-nexus-border rounded focus:outline-none focus:border-nexus-primary bg-nexus-bg"
          />
        </div>

        <div className="pt-2">
          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 px-4 bg-nexus-primary text-white text-xs font-semibold uppercase tracking-wider rounded hover:bg-black transition-colors disabled:opacity-50"
          >
            {loading ? 'Registering Investigation...' : 'Dispatch Investigation to Multi-Agent System'}
          </button>
        </div>
      </form>
    </div>
  );
}
