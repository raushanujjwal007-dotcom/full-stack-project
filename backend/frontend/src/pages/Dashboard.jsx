import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { fetchBooks, scrapeBooks } from '../api';

export default function Dashboard() {
  const [books, setBooks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [scraping, setScraping] = useState(false);
  const [message, setMessage] = useState('');

  
  useEffect(() => {
    loadBooks();
  }, []);

  async function loadBooks() {
    setLoading(true);
    try {
      const res = await fetchBooks();
      setBooks(res.data);
    } catch (err) {
      console.error('Failed to fetch books', err);
    }
    setLoading(false);
  }

  async function handleScrape() {
    setScraping(true);
    setMessage('');
    try {
      const res = await scrapeBooks(2);  
      setMessage(res.data.message);
      loadBooks();  
    } catch (err) {
      setMessage('Scraping failed. Check backend.');
    }
    setScraping(false);
  }

  // Star rating display
  function Stars({ rating }) {
    return (
      <span className="text-yellow-500">
        {'★'.repeat(Math.round(rating || 0))}{'☆'.repeat(5 - Math.round(rating || 0))}
      </span>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-800">📖 Book Library</h1>
        <button
          onClick={handleScrape}
          disabled={scraping}
          className="bg-indigo-600 text-white px-5 py-2 rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition"
        >
          {scraping ? '⏳ Scraping...' : '🔄 Scrape Books'}
        </button>
      </div>

      {/* Status message */}
      {message && (
        <div className="bg-green-100 text-green-800 px-4 py-2 rounded mb-4">
          {message}
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="text-center text-gray-500 py-20">Loading books...</div>
      )}

      {/* Book Grid */}
      {!loading && books.length === 0 && (
        <div className="text-center text-gray-400 py-20">
          No books yet. Click "Scrape Books" to get started!
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {books.map(book => (
          <Link to={`/books/${book.id}`} key={book.id}
            className="bg-white rounded-xl shadow hover:shadow-lg transition overflow-hidden">
            {/* Book Cover */}
            {book.cover_image_url && (
              <img
                src={book.cover_image_url}
                alt={book.title}
                className="w-full h-48 object-cover"
              />
            )}
            <div className="p-4">
              <h3 className="font-semibold text-gray-800 text-sm line-clamp-2">{book.title}</h3>
              <p className="text-gray-500 text-xs mt-1">{book.author || 'Unknown Author'}</p>
              <div className="mt-2 flex items-center gap-2">
                <Stars rating={book.rating} />
                <span className="text-xs text-gray-400">({book.rating})</span>
              </div>
              {book.genre && (
                <span className="inline-block mt-2 bg-indigo-100 text-indigo-700 text-xs px-2 py-0.5 rounded-full">
                  {book.genre}
                </span>
              )}
              {book.sentiment && (
                <span className={`inline-block ml-1 mt-2 text-xs px-2 py-0.5 rounded-full ${
                  book.sentiment === 'positive' ? 'bg-green-100 text-green-700' :
                  book.sentiment === 'negative' ? 'bg-red-100 text-red-700' :
                  'bg-gray-100 text-gray-600'
                }`}>
                  {book.sentiment}
                </span>
              )}
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}