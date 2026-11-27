import React from 'react';
import { AlertCircle, RefreshCw, Home } from 'lucide-react';

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    // Log technical error securely in the console without displaying raw stack to users
    console.error('NEXUS Application Error caught by boundary:', error, errorInfo);
  }

  handleReset = () => {
    this.setState({ hasError: false, error: null });
    window.location.reload();
  };

  handleGoHome = () => {
    this.setState({ hasError: false, error: null });
    window.location.href = '/';
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-[70vh] flex items-center justify-center p-6">
          <div className="max-w-md w-full bg-white border border-nexus-border rounded-xl p-8 shadow-sm text-center space-y-5">
            <div className="w-12 h-12 rounded-full bg-amber-50 border border-amber-200 text-amber-600 flex items-center justify-center mx-auto">
              <AlertCircle size={24} />
            </div>

            <div className="space-y-2">
              <h2 className="text-lg font-bold text-nexus-primary tracking-tight">
                Unable to display this view
              </h2>
              <p className="text-xs text-nexus-secondary leading-relaxed">
                Your investigation details are safe. An unexpected display issue occurred while rendering this section.
              </p>
              {this.state.error?.message && (
                <div className="p-2.5 bg-red-50 border border-red-200 rounded text-left text-xs text-red-700 font-mono break-words">
                  {this.state.error.message}
                </div>
              )}
            </div>

            <div className="flex items-center justify-center gap-3 pt-2">
              <button
                onClick={this.handleReset}
                className="inline-flex items-center gap-1.5 px-4 py-2 bg-nexus-primary text-white text-xs font-semibold rounded-lg hover:bg-black transition-colors"
              >
                <RefreshCw size={12} />
                Try Again
              </button>
              <button
                onClick={this.handleGoHome}
                className="inline-flex items-center gap-1.5 px-4 py-2 bg-nexus-card border border-nexus-border text-nexus-primary text-xs font-semibold rounded-lg hover:bg-nexus-bg transition-colors"
              >
                <Home size={12} />
                Go to Dashboard
              </button>
            </div>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
