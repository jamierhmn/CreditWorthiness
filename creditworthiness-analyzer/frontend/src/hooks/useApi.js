import { useState, useCallback } from 'react';
import ApiService from '../services/api';

const apiService = new ApiService();

export const useApi = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const request = useCallback(async (method, url, data = null) => {
    try {
      setLoading(true);
      setError(null);
      
      let response;
      switch (method) {
        case 'GET':
          response = await apiService.get(url, data);
          break;
        case 'POST':
          response = await apiService.post(url, data);
          break;
        case 'PUT':
          response = await apiService.put(url, data);
          break;
        case 'DELETE':
          response = await apiService.delete(url);
          break;
        default:
          throw new Error(`Unsupported method: ${method}`);
      }
      
      return response;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const get = useCallback((url, params) => request('GET', url, params), [request]);
  const post = useCallback((url, data) => request('POST', url, data), [request]);
  const put = useCallback((url, data) => request('PUT', url, data), [request]);
  const del = useCallback((url) => request('DELETE', url), [request]);

  return {
    loading,
    error,
    get,
    post,
    put,
    delete: del,
    clearError: () => setError(null)
  };
};
