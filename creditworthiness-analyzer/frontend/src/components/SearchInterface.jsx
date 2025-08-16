// ================================================================
// frontend/src/components/SearchInterface.jsx
import React, { useState } from 'react';
import { Search, Filter, Download, ExternalLink } from 'lucide-react';
import { useApi } from '../hooks/useApi';
import ArticleCard from './ArticleCard';

const SearchInterface = () => {
  const { post } = useApi();
  const [searchQuery, setSearchQuery] = useState('');
  const [filters, setFilters] = useState({
    min_relevance: 'LOW',
    risk_score_range: [0, 1],
    entities: '',
    risk_categories: '',
    limit: 20
  });
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showFilters, setShowFilters] = useState(false);
  const [error, setError] = useState('');

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setError('Please enter a search query');
      return;
    }

    try {
      setLoading(true);
      setError('');
      
      const searchPayload = {
        query: searchQuery,
        limit: filters.limit,
        min_relevance: filters.min_relevance,
        risk_score_range: filters.risk_score_range,
        entities: filters.entities ? filters.entities.split(',').map(e => e.trim()) : null,
        risk_categories: filters.risk_categories ? filters.risk_categories.split(',').map(c => c.trim()) : null
      };

      const response = await post('/search/creditworthiness', searchPayload);
      setResults(response);
    } catch (err) {
      setError(err.message || 'Search failed');
    } finally {
      setLoading(false);
    }
  };

  const handleExport = () => {
    const csv = convertToCSV(results);
    downloadCSV(csv, 'creditworthiness_articles.csv');
  };

  const convertToCSV = (data) => {
    if (!data.length) return '';
    
    const headers = ['title', 'relevance_level', 'risk_score', 'entities', 'risk_categories', 'gpt_summary', 'url'];
    const csvContent = [
      headers.join(','),
      ...data.map(row => headers.map(header => {
        let value = row[header] || '';
        if (Array.isArray(value)) value = value.join('; ');
        return `"${value.toString().replace(/"/g, '""')}"`;
      }).join(','))
    ].join('\n');
    
    return csvContent;
  };

  const downloadCSV = (csvContent, filename) => {
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Search Articles</h1>
        <p className="text-gray-600">Search creditworthiness articles with semantic search and advanced filtering</p>
      </div>

      {/* Search Bar */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex space-x-4">
          <div className="flex-1">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="Search for companies, risk factors, financial events..."
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={`px-4 py-2 border rounded-lg flex items-center ${
              showFilters ? 'bg-blue-50 border-blue-300 text-blue-700' : 'border-gray-300 text-gray-700'
            }`}
          >
            <Filter className="h-4 w-4 mr-2" />
            Filters
          </button>
          
          <button
            onClick={handleSearch}
            disabled={loading}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 flex items-center"
          >
            {loading ? (
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
            ) : (
              <Search className="h-4 w-4 mr-2" />
            )}
            Search
          </button>
        </div>

        {/* Filters Panel */}
        {showFilters && (
          <div className="mt-6 pt-6 border-t space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Minimum Relevance
                </label>
                <select
                  value={filters.min_relevance}
                  onChange={(e) => setFilters({...filters, min_relevance: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                >
                  <option value="LOW">Low</option>
                  <option value="MEDIUM">Medium</option>
                  <option value="HIGH">High</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Risk Score Range
                </label>
                <div className="flex space-x-2">
                  <input
                    type="number"
                    min="0"
                    max="1"
                    step="0.1"
                    value={filters.risk_score_range[0]}
                    onChange={(e) => setFilters({
                      ...filters,
                      risk_score_range: [parseFloat(e.target.value), filters.risk_score_range[1]]
                    })}
                    className="w-full px-2 py-1 border border-gray-300 rounded text-sm"
                    placeholder="Min"
                  />
                  <input
                    type="number"
                    min="0"
                    max="1"
                    step="0.1"
                    value={filters.risk_score_range[1]}
                    onChange={(e) => setFilters({
                      ...filters,
                      risk_score_range: [filters.risk_score_range[0], parseFloat(e.target.value)]
                    })}
                    className="w-full px-2 py-1 border border-gray-300 rounded text-sm"
                    placeholder="Max"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Entities (comma-separated)
                </label>
                <input
                  type="text"
                  value={filters.entities}
                  onChange={(e) => setFilters({...filters, entities: e.target.value})}
                  placeholder="Apple, Microsoft, SEC"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Risk Categories
                </label>
                <input
                  type="text"
                  value={filters.risk_categories}
                  onChange={(e) => setFilters({...filters, risk_categories: e.target.value})}
                  placeholder="Credit Risk, Market Risk"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
                />
              </div>
            </div>

            <div className="flex justify-between items-center">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Number of Results
                </label>
                <input
                  type="number"
                  min="1"
                  max="100"
                  value={filters.limit}
                  onChange={(e) => setFilters({...filters, limit: parseInt(e.target.value)})}
                  className="w-24 px-3 py-2 border border-gray-300 rounded-md"
                />
              </div>
              
              <button
                onClick={() => setFilters({
                  min_relevance: 'LOW',
                  risk_score_range: [0, 1],
                  entities: '',
                  risk_categories: '',
                  limit: 20
                })}
                className="text-sm text-gray-600 hover:text-gray-800"
              >
                Reset Filters
              </button>
            </div>
          </div>
        )}

        {error && (
          <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
            <p className="text-sm text-red-700">{error}</p>
          </div>
        )}
      </div>

      {/* Results */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b flex justify-between items-center">
          <h2 className="text-lg font-semibold">
            Search Results {results.length > 0 && `(${results.length})`}
          </h2>
          
          {results.length > 0 && (
            <button
              onClick={handleExport}
              className="flex items-center px-3 py-1 text-sm border border-gray-300 rounded-md hover:bg-gray-50"
            >
              <Download className="h-4 w-4 mr-1" />
              Export CSV
            </button>
          )}
        </div>

        <div className="p-6">
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
            </div>
          ) : results.length === 0 ? (
            <div className="text-center py-12">
              <Search className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500">
                {searchQuery ? 'No articles found matching your criteria' : 'Enter a search query to get started'}
              </p>
            </div>
          ) : (
            <div className="space-y-6">
              {results.map((article, index) => (
                <ArticleCard key={index} article={article} />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SearchInterface;