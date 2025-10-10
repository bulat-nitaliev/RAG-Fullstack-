// src/App.jsx
import { useState } from 'react';
import { FileUpload } from './components/FileUpload';
import { QueryForm } from './components/QueryForm';

function App() {
  const [uploadCount, setUploadCount] = useState(0);

  const handleUploadSuccess = () => {
    setUploadCount(prev => prev + 1);
    // Можно показать уведомление
  };

  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4 sm:px-6">
      <div className="max-w-3xl mx-auto space-y-8">
        <header className="text-center">
          <h1 className="text-3xl font-bold text-gray-900">RAG Assistant</h1>
          <p className="mt-2 text-gray-600">
            Загружайте документы и задавайте вопросы — система найдёт ответы в ваших файлах.
          </p>
        </header>

        <FileUpload onUploadSuccess={handleUploadSuccess} />
        <QueryForm />

        {uploadCount > 0 && (
          <div className="text-center text-sm text-gray-500">
            Загружено документов: {uploadCount}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;