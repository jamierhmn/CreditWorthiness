import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { TrendingUp, AlertTriangle, FileText, Clock } from 'lucide-react';

const Dashboard = () => {
  const [analytics, setAnalytics] = useState({
    total_articles: 0,
    relevance_breakdown: { HIGH: 0, MEDIUM: 0, LOW: 0 },
    risk_categories: {},
    recent_articles: []
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Mock data for demonstration
    setTimeout(() => {
      setAnalytics({
        total_articles: 150,
        relevance_breakdown: { HIGH: 20, MEDIUM: 50, LOW: 80 },
        risk_categories: { 'Credit Risk': 30, 'Market Risk': 25, 'Regulatory Risk': 20 },
        recent_articles: [
          {
            title: 'Sample Financial Article',
            gpt_summary: 'This is a sample article for demonstration',
            relevance_level: 'HIGH',
            source: 'Reuters'
          }
        ]
      });
      setLoading(false);
    }, 1000);
  }, []);

  const relevanceData = [
    { name: 'High', value: analytics.relevance_breakdown.HIGH, color: '#EF4444' },
    { name: 'Medium', value: analytics.relevance_breakdown.MEDIUM, color: '#F59E0B' },
    { name: 'Low', value: analytics.relevance_breakdown.LOW, color: '#10B981' }
  ];

  const riskCategoryData = Object.entries(analytics.risk_categories).map(([category, count]) => ({
    category,
    count
  }));

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Creditworthiness Analysis Dashboard</h1>
        <p className="text-gray-600">Real-time insights from GPT-enhanced financial news analysis</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <FileText className="h-8 w-8 text-blue-500" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Articles</p>
              <p className="text-2xl font-bold text-gray-900">{analytics.total_articles}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <AlertTriangle className="h-8 w-8 text-red-500" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">High Risk</p>
              <p className="text-2xl font-bold text-gray-900">{analytics.relevance_breakdown.HIGH}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <TrendingUp className="h-8 w-8 text-green-500" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Relevance Rate</p>
              <p className="text-2xl font-bold text-gray-900">
                {analytics.total_articles > 0 
                  ? Math.round((Object.values(analytics.relevance_breakdown).reduce((a, b) => a + b, 0) / analytics.total_articles) * 100)
                  : 0}%
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <Clock className="h-8 w-8 text-purple-500" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Last Updated</p>
              <p className="text-sm font-bold text-gray-900">
                {new Date().toLocaleDateString()}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Relevance Breakdown */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold mb-4">Relevance Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={relevanceData}
                cx="50%"
                cy="50%"
                outerRadius={80}
                dataKey="value"
                label={({name, value}) => `${name}: ${value}`}
              >
                {relevanceData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Risk Categories */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold mb-4">Risk Categories</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={riskCategoryData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis 
                dataKey="category" 
                angle={-45}
                textAnchor="end"
                height={100}
                interval={0}
              />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#3B82F6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent Articles */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b">
          <h3 className="text-lg font-semibold">Recent Articles</h3>
        </div>
        <div className="p-6">
          {analytics.recent_articles.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No recent articles available</p>
          ) : (
            <div className="space-y-4">
              {analytics.recent_articles.slice(0, 5).map((article, index) => (
                <div key={index} className="border-l-4 border-blue-500 pl-4">
                  <h4 className="font-semibold text-gray-900">{article.title}</h4>
                  <p className="text-sm text-gray-600 mt-1">{article.gpt_summary}</p>
                  <div className="flex items-center mt-2 space-x-4">
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      article.relevance_level === 'HIGH' ? 'bg-red-100 text-red-800' :
                      article.relevance_level === 'MEDIUM' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-green-100 text-green-800'
                    }`}>
                      {article.relevance_level}
                    </span>
                    <span className="text-xs text-gray-500">{article.source}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
