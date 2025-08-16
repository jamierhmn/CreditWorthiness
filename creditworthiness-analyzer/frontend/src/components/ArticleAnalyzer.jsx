// frontend/src/components/ArticleAnalyzer.jsx
import React, { useState } from 'react';
import { FileText, Brain, AlertCircle, CheckCircle, Clock } from 'lucide-react';
import { useApi } from '../hooks/useApi';

const ArticleAnalyzer = () => {
  const { post } = useApi();
  const [article, setArticle] = useState({
    title: '',
    content: '',
    url: ''
  });
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleAnalyze = async () => {
    if (!article.title.trim() || !article.content.trim()) {
      setError('Please provide both title and content');
      return;
    }

    try {
      setLoading(true);
      setError('');
      const result = await post('/analysis/article', article);
      setAnalysis(result);
    } catch (err) {
      setError(err.message || 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setArticle({ title: '', content: '', url: '' });
    setAnalysis(null);
    setError('');
  };

  const getRelevanceColor = (level) => {
    switch (level) {
      case 'HIGH': return 'text-red-600 bg-red-50 border-red-200';
      case 'MEDIUM': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'LOW': return 'text-blue-600 bg-blue-50 border-blue-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const getRiskScoreColor = (score) => {
    if (score >= 0.7) return 'text-red-600';
    if (score >= 0.4) return 'text-yellow-600';
    return 'text-green-600';
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Article Analyzer</h1>
        <p className="text-gray-600">Analyze individual articles for creditworthiness relevance using GPT-4</p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4 flex items-center">
          <FileText className="h-5 w-5 mr-2" />
          Article Input
        </h2>
        
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Article Title *
            </label>
            <input
              type="text"
              value={article.title}
              onChange={(e) => setArticle({...article, title: e.target.value})}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter article title..."
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Article URL (optional)
            </label>
            <input
              type="url"
              value={article.url}
              onChange={(e) => setArticle({...article, url: e.target.value})}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="https://example.com/article..."
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Article Content *
            </label>
            <textarea
              value={article.content}
              onChange={(e) => setArticle({...article, content: e.target.value})}
              rows={8}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Paste the full article content here..."
            />
          </div>
        </div>

        {error && (
          <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
            <div className="flex">
              <AlertCircle className="h-5 w-5 text-red-400" />
              <div className="ml-3">
                <p className="text-sm text-red-700">{error}</p>
              </div>
            </div>
          </div>
        )}

        <div className="mt-6 flex space-x-3">
          <button
            onClick={handleAnalyze}
            disabled={loading}
            className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Analyzing...
              </>
            ) : (
              <>
                <Brain className="h-4 w-4 mr-2" />
                Analyze with GPT-4
              </>
            )}
          </button>
          
          <button
            onClick={handleClear}
            className="px-4 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50"
          >
            Clear
          </button>
        </div>
      </div>

      {/* Analysis Results */}
      {analysis && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center">
            <CheckCircle className="h-5 w-5 mr-2 text-green-600" />
            Analysis Results
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Key Metrics */}
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Relevance Level</label>
                <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium border ${getRelevanceColor(analysis.relevance_level)}`}>
                  {analysis.relevance_level}
                </span>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Risk Score</label>
                <div className="flex items-center">
                  <span className={`text-lg font-bold ${getRiskScoreColor(analysis.risk_score)}`}>
                    {(analysis.risk_score * 100).toFixed(1)}%
                  </span>
                  <div className="ml-3 flex-1 bg-gray-200 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full ${
                        analysis.risk_score >= 0.7 ? 'bg-red-500' :
                        analysis.risk_score >= 0.4 ? 'bg-yellow-500' : 'bg-green-500'
                      }`}
                      style={{ width: `${analysis.risk_score * 100}%` }}
                    ></div>
                  </div>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Confidence Score</label>
                <span className="text-lg font-semibold text-gray-900">
                  {(analysis.confidence_score * 100).toFixed(1)}%
                </span>
              </div>

              {analysis.timeline && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Timeline</label>
                  <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                    <Clock className="h-3 w-3 mr-1" />
                    {analysis.timeline}
                  </span>
                </div>
              )}
            </div>

            {/* Extracted Information */}
            <div className="space-y-4">
              {analysis.entities.length > 0 && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Entities</label>
                  <div className="flex flex-wrap gap-1">
                    {analysis.entities.map((entity, index) => (
                      <span key={index} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                        {entity}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {analysis.risk_categories.length > 0 && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Risk Categories</label>
                  <div className="flex flex-wrap gap-1">
                    {analysis.risk_categories.map((category, index) => (
                      <span key={index} className="px-2 py-1 bg-orange-100 text-orange-800 text-xs rounded-full">
                        {category}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {analysis.risk_factors.length > 0 && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Risk Factors</label>
                  <div className="space-y-1">
                    {analysis.risk_factors.map((factor, index) => (
                      <div key={index} className="text-sm text-gray-700 bg-gray-50 px-2 py-1 rounded">
                        • {factor}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Summary */}
          {analysis.summary && (
            <div className="mt-6 pt-6 border-t">
              <label className="block text-sm font-medium text-gray-700 mb-2">GPT Summary</label>
              <p className="text-gray-700 bg-gray-50 p-3 rounded-md">{analysis.summary}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ArticleAnalyzer;
