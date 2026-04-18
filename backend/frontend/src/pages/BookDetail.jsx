import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { fetchBookDetail, fetchRecommendations } from '../api';

export default function BookDetail() {
  const { id } = useParams();
  const [book, setBook] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [bookRes, recRes] = await Promise.all([
          fetchBookDetail(id),
          fetchRecommendations(id)
        ]);
        setBook(bookRes.data);
        setRecommendations(recRes.data.recommendations || []);
      } catch (err) {
        console.error('Failed to load book details', err);
      }
      setLoading(false);
    }
    load();
  }, [id]);

  if (loading) return <div className="text-center py-20 text-gray-500">Loading...</div>;
  if (!book) return <div className="text-center py-20 text-red-500">Book not found</div>;

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* Back button */}
      <Link to="/" className="text-indigo-600 hover:underline text-sm mb-4 inline-block">
        ← Back to Library
      </Link>

      <div className="bg-white rounded-xl shadow p-6 flex gap-6">
        {/* Cover image */}
        {book.cover_image_url && (
          <img src={book.cover_image_url} alt={book.title}
            className="w-40 h-56 object-cover rounded-lg shadow" />
        )}

        <div className="flex-1">
          <h1 className="text-2xl font-bold text-gray-800">{book.title}</h1>
          <p className="text-gray-500 mt-1">by {book.author || 'Unknown'}</p>

          <div className="flex gap-2 mt-3 flex-wrap">
            {book.genre && (
              <span className="bg-indigo-100 text-indigo-700 px-3 py-1 rounded-full text-sm">
                {book.genre}
              </span>
            )}
            {book.sentiment && (
              <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm">
                {book.sentiment}
              </span>
            )}
            {book.rating && (
              <span className="bg-yellow-100 text-yellow-700 px-3 py-1 rounded-full text-sm">
                ⭐ {book.rating}/5
              </span>
            )}
          </div>

          {/* AI Summary */}
          {book.summary && (
            <div className="mt-4 bg-indigo-50 p-4 rounded-lg">
              <h3 className="font-semibold text-indigo-800 mb-1">🤖 AI Summary</h3>
              <p className="text-gray-700 text-sm">{book.summary}</p>
            </div>
          )}

          {/* Full Description */}
          {book.description && (
            <div className="mt-4">
              <h3 className="font-semibold text-gray-700 mb-1">Description</h3>
              <p className="text-gray-600 text-sm leading-relaxed">{book.description}</p>
            </div>
          )}

          {/* Link to original */}
          {book.book_url && (
            <a href={book.book_url} target="_blank" rel="noreferrer"
              className="inline-block mt-4 text-indigo-600 hover:underline text-sm">
              View on source site →
            </a>
          )}
        </div>
      </div>

      {/* Recommendations */}
      {recommendations.length > 0 && (
        <div className="mt-8">
          <h2 className="text-xl font-bold text-gray-800 mb-4">
            📚 You might also like...
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-4">
            {recommendations.map(rec => (
              <Link to={`/books/${rec.id}`} key={rec.id}
                className="bg-white rounded-lg shadow hover:shadow-md transition p-3 text-center">
                {rec.cover_image_url && (
                  <img src={rec.cover_image_url} alt={rec.title}
                    className="w-full h-32 object-cover rounded mb-2" />
                )}
                <p className="text-xs font-medium text-gray-700 line-clamp-2">{rec.title}</p>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}