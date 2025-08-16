// ================================================================
// frontend/src/components/NewsScrapingPanel.jsx
import React, { useState } from 'react';
import { Download, Play, RefreshCw, CheckCircle, AlertCircle, Clock } from 'lucide-react';
import { useApi } from '../hooks/useApi';

const NewsScrapingPanel = () => {
  const { post, get } = useApi();
  const [scrapingConfig, setScrapingConfig] = useState({
    days_back: 7,
    articles_per_query: 50,
    min_relevance: 'LOW'
  });
  const [taskStatus, setTaskStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleStartScraping = async () => {
    try {
      setLoading(true);
      setError('');
      const response = await post('/scraping/start', scrapingConfig);
      setTaskStatus(response);
      
      // Start polling for status updates
      pollTaskStatus(response.task_id);
    } catch (err) {
      setError(err.message || 'Failed to start scraping');
    } finally {
      setLoading(false);
    }
  };

  const pollTaskStatus = async (taskId) => {
    const pollInterval = setInterval(async () => {
      try {
        const status = await get(`/scraping/status/${taskId}`);
        setTaskStatus(status);
        
        if (status.status === 'completed' || status.status === 'failed') {
          clearInterval(pollInterval);
        }
      } catch (err) {
        console.error('Error polling task status:', err);
        clearInterval(pollInterval);
      }
    }, 2000);
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'started':
      case 'scraping':
      case 'analyzing':
      case 'storing':
        return <RefreshCw className="h-5 w-5 animate-spin text-blue-600" />;
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-600" />;
      case 'failed':
        return <AlertCircle className="h-5 w-5 text-red-600" />;
      default:
        return <Clock className="h-5 w-5 text-gray-600" />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-50 border-green-200';
      case 'failed':
        return 'text-red-600 bg-red-50 border-red-200';
      case 'started':
      case 'scraping':
      case 'analyzing':
      case 'storing':
        return 'text-blue-600 bg-blue-50 border-blue-200';
      default:
        return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">News Scraping</h1>
        <p className="text-gray-600">Start comprehensive financial news scraping with GPT-4 analysis</p>
      </div>

      {/* Configuration */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4 flex items-center">
          <Download className="h-5 w-5 mr-2" />
          Scraping Configuration
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Days Back
            </label>
            <input
              type="number"
              min="1"
              max="30"
              value={scrapingConfig.days_back}
              onChange={(e) => setScrapingConfig({
                ...scrapingConfig,
                days_back: parseInt(e.target.value)
              })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">How many days to look back</p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Articles per Query
            </label>
            <input
              type="number"
              min="10"
              max="100"
              value={scrapingConfig.articles_per_query}
              onChange={(e) => setScrapingConfig({
                ...scrapingConfig,
                articles_per_query: parseInt(e.target.value)
              })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">Articles per search query</p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Minimum Relevance
            </label>
            <select
              value={scrapingConfig.min_relevance}
              onChange={(e) => setScrapingConfig({
                ...scrapingConfig,
                min_relevance: e.target.value
              })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="LOW">Low</option>
              <option value="MEDIUM">Medium</option>
              <option value="HIGH">High</option>
            </select>
            <p className="text-xs text-gray-500 mt-1">Minimum relevance to store</p>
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

        <div className="mt-6">
          <button
            onClick={handleStartScraping}
            disabled={loading || (taskStatus && ['started', 'scraping', 'analyzing', 'storing'].includes(taskStatus.status))}
            className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Starting...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 mr-2" />
                Start Scraping
              </>
            )}
          </button>
        </div>
      </div>

      {/* Task Status */}
      {taskStatus && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Scraping Status</h2>
          
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                {getStatusIcon(taskStatus.status)}
                <span className={`ml-2 px-3 py-1 rounded-full text-sm font-medium border ${getStatusColor(taskStatus.status)}`}>
                  {taskStatus.status.toUpperCase()}
                </span>
              </div>
              <span className="text-sm text-gray-500">Task ID: {taskStatus.task_id}</span>
            </div>

            <p className="text-gray-700">{taskStatus.message}</p>

            {taskStatus.progress && (
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="font-medium text-gray-900 mb-3">Progress</h4>
                <div className="grid grid-cols-3 gap-4 text-center">
                  <div>
                    <div className="text-2xl font-bold text-blue-600">
                      {taskStatus.progress.articles_scraped || 0}
                    </div>
                    <div className="text-sm text-gray-600">Articles Scraped</div>
                  </div>
                  <div>
                    <div className="text-2xl font-bold text-yellow-600">
                      {taskStatus.progress.articles_analyzed || 0}
                    </div>
                    <div className="text-sm text-gray-600">Articles Analyzed</div>
                  </div>
                  <div>
                    <div className="text-2xl font-bold text-green-600">
                      {taskStatus.progress.articles_stored || 0}
                    </div>
                    <div className="text-sm text-gray-600">Articles Stored</div>
                  </div>
                </div>
                
                {taskStatus.progress.articles_scraped > 0 && (
                  <div className="mt-4">
                    <div className="flex justify-between text-sm text-gray-600 mb-1">
                      <span>Relevance Rate</span>
                      <span>
                        {((taskStatus.progress.articles_analyzed / taskStatus.progress.articles_scraped) * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-green-500 h-2 rounded-full"
                        style={{
                          width: `${(taskStatus.progress.articles_analyzed / taskStatus.progress.articles_scraped) * 100}%`
                        }}
                      ></div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Information Panel */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-blue-900 mb-3">How It Works</h3>
        <div className="space-y-2 text-sm text-blue-800">
          <p>• <strong>Step 1:</strong> Scrapes financial news using 20+ broad search queries</p>
          <p>• <strong>Step 2:</strong> Analyzes each article with GPT-4 for creditworthiness relevance</p>
          <p>• <strong>Step 3:</strong> Extracts entities, risk factors, and key parameters</p>
          <p>• <strong>Step 4:</strong> Stores only relevant articles in Weaviate with rich metadata</p>
          <p>• <strong>Result:</strong> 95%+ relevance rate vs 20% with traditional keyword filtering</p>
        </div>
      </div>
    </div>
  );
};

export default NewsScrapingPanel;
