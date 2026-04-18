import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { askQuestion, fetchHistory } from '../api';

export default function QAPage() {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);

  // Load past Q&A history on mount
  useEffect(() => {
    fetchHistory().then(res => setHistory(res.data));
  }, []);

  async function handleAsk() {
    if (!question.trim()) return;
    setLoading(true);
    setAnswer(null);
    try {
      const res = await askQuestion(question);
      setAnswer(res.data);
      // Add to history at the top
      setHistory(prev => [res.data, ...prev]);
    } catch (err) {
      setAnswer({ answer: 'Error contacting AI. Is the backend running?' });
    }
    setLoading(false);
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-gray-800 mb-2">🤖 Ask the Book AI</h1>
      <p className="text-gray-500 text-sm mb-6">
        Ask anything about the books in the library. The AI uses RAG to find relevant info.
      </p>

      {/* Question Input */}
      <div className="flex gap-3">
        <input
          type="text"
          placeholder="e.g. What mystery books are available?"
          value={question}
          onChange={e => setQuestion(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleAsk()}
          className="flex-1 border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
        <button
          onClick={handleAsk}
          disabled={loading}
          className="bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition"
        >
          {loading ? '⏳' : 'Ask'}
        </button>
      </div>

      {/* Answer Display */}
      {loading && (
        <div className="mt-6 text-center text-gray-400">Thinking...</div>
      )}

      {answer && (
        <div className="mt-6 bg-white rounded-xl shadow p-6">
          <h3 className="font-semibold text-gray-700 mb-3">Answer:</h3>
          <p className="text-gray-800 leading-relaxed whitespace-pre-wrap">{answer.answer}</p>

          {/* Show cached indicator */}
          {answer.cached && (
            <span className="inline-block mt-3 text-xs bg-gray-100 text-gray-500 px-2 py-1 rounded">
              ⚡ Cached response
            </span>
          )}

          {/* Source books */}
          {answer.source_books && answer.source_books.length > 0 && (
            <div className="mt-4 border-t pt-3">
              <p className="text-xs text-gray-500 mb-2">Sources used:</p>
              <div className="flex flex-wrap gap-2">
                {answer.source_books.map(b => (
                  <Link key={b.id} to={`/books/${b.id}`}
                    className="text-xs bg-indigo-50 text-indigo-700 px-2 py-1 rounded hover:bg-indigo-100">
                    📖 {b.title}
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Q&A History */}
      {history.length > 0 && (
        <div className="mt-10">
          <h2 className="text-lg font-semibold text-gray-700 mb-4">🕓 Recent Questions</h2>
          <div className="space-y-4">
            {history.slice(0, 10).map((item, idx) => (
              <div key={idx} className="bg-white rounded-lg shadow p-4">
                <p className="font-medium text-gray-800 text-sm">Q: {item.question}</p>
                <p className="text-gray-600 text-sm mt-1 line-clamp-3">A: {item.answer}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}