import { Link } from 'react-router-dom';

export default function Navbar() {
  return (
    <nav className="bg-indigo-700 text-white px-6 py-4 flex justify-between items-center shadow">
      <Link to="/" className="text-xl font-bold tracking-wide">📚 BookIntel</Link>
      <div className="flex gap-6 text-sm font-medium">
        <Link to="/" className="hover:text-indigo-200 transition">Dashboard</Link>
        <Link to="/qa" className="hover:text-indigo-200 transition">Ask AI</Link>
      </div>
    </nav>
  );
}