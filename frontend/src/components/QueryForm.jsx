// src/components/QueryForm.jsx
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useRagQuery } from '../hooks/useRagQuery';

const querySchema = z.object({
  question: z.string().min(3, 'Вопрос должен содержать минимум 3 символа'),
});

export const QueryForm = () => {
  const { query, isLoading, error, data } = useRagQuery();
  const [submitted, setSubmitted] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(querySchema),
    defaultValues: { question: '' }
  });

  const onSubmit = async (data) => {
    await query(data.question);
    setSubmitted(true);
    reset();
  };

  return (
    <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Задать вопрос</h2>
      <p className="text-gray-600 mb-4">
        Система найдёт релевантную информацию в загруженных документах и даст ответ.
      </p>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div>
          <textarea
            {...register('question')}
            placeholder="Например: Что такое RAG?"
            rows="3"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
          {errors.question && (
            <p className="text-red-500 text-sm mt-1">{errors.question.message}</p>
          )}
        </div>

        <button
          type="submit"
          disabled={isLoading}
          className="w-full py-2 px-4 bg-primary-500 hover:bg-primary-600 
            text-white font-medium rounded-lg transition disabled:opacity-50"
        >
          {isLoading ? 'Генерация ответа...' : 'Получить ответ'}
        </button>
      </form>

      {error && <div className="mt-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{error}</div>}

      {submitted && data && (
        <div className="mt-6 animate-fadeIn">
          <h3 className="font-medium text-gray-800 mb-2">Ответ:</h3>
          <div className="prose prose-sm max-w-none text-gray-700 bg-gray-50 p-4 rounded-lg">
            {data.answer}
          </div>
          <div className="mt-3 text-xs text-gray-500">
            Использовано {data.sources_count} фрагмент(ов) из документов.
          </div>
        </div>
      )}
    </div>
  );
};