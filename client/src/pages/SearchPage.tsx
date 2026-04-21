import { useState } from 'react';
import { api } from '../lib/api';
import { Search } from 'lucide-react';
import { cn } from '../lib/cn';

interface SearchResult {
  id: string;
  type: 'task' | 'issue' | 'feedback' | 'note';
  title: string;
  description: string | null;
  date: string;
}

const typeBadgeColors: Record<string, string> = {
  task: 'bg-blue-100 text-blue-700 dark:bg-blue-900/50 dark:text-blue-300',
  issue: 'bg-amber-100 text-amber-700 dark:bg-amber-900/50 dark:text-amber-300',
  feedback: 'bg-green-100 text-green-700 dark:bg-green-900/50 dark:text-green-300',
  note: 'bg-purple-100 text-purple-700 dark:bg-purple-900/50 dark:text-purple-300',
};

export default function SearchPage() {
  const [query, setQuery] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setSearched(true);
    try {
      const params = new URLSearchParams({ q: query });
      if (typeFilter) params.set('type', typeFilter);
      const res = await api.get<SearchResult[]>(`/search?${params}`);
      setResults(res);
    } catch {
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Search</h2>

      <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-3">
        <div className="flex-1 relative">
          <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search tasks, issues, feedback, notes..."
            className="w-full pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
          />
        </div>
        <select
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white text-sm"
        >
          <option value="">All Types</option>
          <option value="task">Tasks</option>
          <option value="issue">Issues</option>
          <option value="feedback">Feedback</option>
          <option value="note">Notes</option>
        </select>
        <button
          type="submit"
          disabled={loading}
          className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-lg text-sm font-medium transition-colors"
        >
          {loading ? 'Searching...' : 'Search'}
        </button>
      </form>

      {loading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" />
        </div>
      ) : searched && results.length === 0 ? (
        <div className="text-center py-12 text-gray-500 dark:text-gray-400">No results found</div>
      ) : (
        <div className="space-y-3">
          {results.map((result) => (
            <div
              key={`${result.type}-${result.id}`}
              className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4"
            >
              <div className="flex items-center gap-2 mb-1">
                <span className={cn('px-2 py-0.5 rounded-full text-xs font-medium capitalize', typeBadgeColors[result.type] || 'bg-gray-100 text-gray-600')}>
                  {result.type}
                </span>
                <h3 className="font-medium text-gray-900 dark:text-white">{result.title}</h3>
              </div>
              {result.description && (
                <p className="text-sm text-gray-600 dark:text-gray-400 mt-1 line-clamp-2">{result.description}</p>
              )}
              <p className="text-xs text-gray-400 mt-2">{result.date}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
