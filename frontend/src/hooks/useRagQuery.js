// src/hooks/useRagQuery.js
import { useState } from 'react';
import { apiClient } from '../api/client';

export const useRagQuery = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);

  const query = async (question, topK = 4) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await apiClient.post('/query', { question, top_k: topK });
      setData(response.data);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка при запросе');
      throw err;
    } finally {
      setIsLoading(false);
    }
  };

  return { query, isLoading, error, data };
};