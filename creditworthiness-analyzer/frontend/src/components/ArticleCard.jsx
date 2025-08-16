// ================================================================
// frontend/src/components/ArticleCard.jsx
import React from 'react';
import { ExternalLink, Clock, Building, AlertTriangle } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';

const ArticleCard = ({ article }) => {
  const getRelevanceColor = (level) => {
    switch (level) {
      case 'HIGH': return 'bg-red-100 text-red-800 border-red-200';
      case 'MEDIUM': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'LOW': return 'bg-blue-100 text-blue-800 border-blue-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getRiskScoreColor = (score) => {
    if (score >= 0.7) return 'text-red-600';
    if (score >= 0.4) return 'text-yellow-600';
    return 'text-green-600';
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Unknown';
    try {
      return formatDistanceToNow(new Date(dateString), { addSuffix: true });
    } catch {
      return 'Unknown';
    }
  };

  return (
    <div className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow">
      {/* Header */}
      <div className="flex justify-between items-start mb-3">
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            {article.title}
          </h3>
          
          <div className="flex items-center space-x-4 text-sm text-gray-600">
            <span className="flex items-center">
              <Building className="h-4 w-4 mr-1" />
              {article.source || 'Unknown Source'}
            </span>
            
            <span className="flex items-center">
              <Clock className="h-4 w-4 mr-1" />
              {formatDate(article.published_at)}
            </span>
            
            {article.url && (
              <a
                href={article.url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center text-blue-600 hover:text-blue-800"
              >
                <ExternalLink className="h-4 w-4 mr-1" />
                View Original
              </a>
            )}
          </div>
        </div>

        <div className="flex flex-col items-end space-y-2">
          <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getRelevanceColor(article.relevance_level)}`}>
            {article.relevance_level}
          </span>
          
          <div className="text-right">
            <div className="text-sm text-gray-600">Risk Score</div>
            <div className={`text-lg font-bold ${getRiskScoreColor(article.risk_score)}`}>
              {(article.risk_score * 100).toFixed(1)}%
            </div>
          </div>
        </div>
      </div>

      {/* Summary */}
      {article.gpt_summary && (
        <div className="mb-4">
          <p className="text-gray-700 bg-gray-50 p-3 rounded-md">
            {article.gpt_summary}
          </p>
        </div>
      )}

      {/* Tags and Metadata */}
      <div className="space-y-3">
        {/* Entities */}
        {article.entities && article.entities.length > 0 && (
          <div>
            <span className="text-sm font-medium text-gray-700 mr-2">Entities:</span>
            <div className="inline-flex flex-wrap gap-1">
              {article.entities.map((entity, index) => (
                <span key={index} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                  {entity}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Risk Categories */}
        {article.risk_categories && article.risk_categories.length > 0 && (
          <div>
            <span className="text-sm font-medium text-gray-700 mr-2">Risk Categories:</span>
            <div className="inline-flex flex-wrap gap-1">
              {article.risk_categories.map((category, index) => (
                <span key={index} className="px-2 py-1 bg-orange-100 text-orange-800 text-xs rounded-full">
                  {category}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Risk Factors */}
        {article.risk_factors && article.risk_factors.length > 0 && (
          <div>
            <span className="text-sm font-medium text-gray-700 mr-2">Risk Factors:</span>
            <div className="space-y-1">
              {article.risk_factors.slice(0, 3).map((factor, index) => (
                <div key={index} className="flex items-start text-sm text-gray-700">
                  <AlertTriangle className="h-3 w-3 mt-0.5 mr-2 text-orange-500 flex-shrink-0" />
                  {factor}
                </div>
              ))}
              {article.risk_factors.length > 3 && (
                <div className="text-sm text-gray-500">
                  +{article.risk_factors.length - 3} more risk factors
                </div>
              )}
            </div>
          </div>
        )}

        {/* Timeline and Confidence */}
        <div className="flex justify-between items-center pt-2 border-t">
          {article.timeline && (
            <span className="text-sm text-gray-600">
              Timeline: <span className="font-medium">{article.timeline}</span>
            </span>
          )}
          
          {article.confidence_score && (
            <span className="text-sm text-gray-600">
              Confidence: <span className="font-medium">{(article.confidence_score * 100).toFixed(1)}%</span>
            </span>
          )}
        </div>
      </div>
    </div>
  );
};

export default ArticleCard;