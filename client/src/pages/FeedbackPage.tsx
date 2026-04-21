import { useState, useEffect, useCallback } from 'react';
import { api } from '../lib/api';
import type { FeedbackEntry, PaginatedResponse } from '../types/models';
import { Plus, Pencil, Trash2, X } from 'lucide-react';
import { cn } from '../lib/cn';

const feedbackTypes: FeedbackEntry['type'][] = ['Positive', 'Suggestion', 'Concern'];

const typeColors: Record<FeedbackEntry['type'], string> = {
  Positive: 'bg-green-100 text-green-700 dark:bg-green-900/50 dark:text-green-300',
  Suggestion: 'bg-blue-100 text-blue-700 dark:bg-blue-900/50 dark:text-blue-300',
  Concern: 'bg-amber-100 text-amber-700 dark:bg-amber-900/50 dark:text-amber-300',
};

interface FeedbackForm {
  subject: string;
  type: FeedbackEntry['type'];
  details: string;
  date: string;
}

const emptyForm: FeedbackForm = {
  subject: '',
  type: 'Positive',
  details: '',
  date: new Date().toISOString().split('T')[0],
};

export default function FeedbackPage() {
  const [items, setItems] = useState<FeedbackEntry[]>([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form, setForm] = useState<FeedbackForm>(emptyForm);
  const [filterType, setFilterType] = useState('');
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({ page: String(page), limit: '10' });
      if (filterType) params.set('type', filterType);
      const res = await api.get<PaginatedResponse<FeedbackEntry>>(`/feedback?${params}`);
      setItems(res.data);
      setTotalPages(res.total_pages);
    } catch {
      setItems([]);
    } finally {
      setLoading(false);
    }
  }, [page, filterType]);

  useEffect(() => { load(); }, [load]);

  const openCreate = () => { setEditingId(null); setForm(emptyForm); setError(''); setShowModal(true); };

  const openEdit = (item: FeedbackEntry) => {
    setEditingId(item.id);
    setForm({ subject: item.subject, type: item.type, details: item.details, date: item.date });
    setError('');
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      if (editingId) {
        await api.put(`/feedback/${editingId}`, form);
      } else {
        await api.post('/feedback', form);
      }
      setShowModal(false);
      load();
    } catch {
      setError('Failed to save feedback');
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this feedback?')) return;
    try { await api.delete(`/feedback/${id}`); load(); } catch { /* ignore */ }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Feedback</h2>
        <button onClick={openCreate} className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium transition-colors">
          <Plus size={18} /> New Feedback
        </button>
      </div>

      <div className="flex flex-wrap gap-3">
        <select value={filterType} onChange={(e) => { setFilterType(e.target.value); setPage(1); }} className="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white text-sm">
          <option value="">All Types</option>
          {feedbackTypes.map((t) => <option key={t} value={t}>{t}</option>)}
        </select>
      </div>

      {loading ? (
        <div className="flex justify-center py-12"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" /></div>
      ) : items.length === 0 ? (
        <div className="text-center py-12 text-gray-500 dark:text-gray-400">No feedback found</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-medium text-gray-900 dark:text-white">{item.subject}</h3>
                    <span className={cn('px-2 py-0.5 rounded-full text-xs font-medium', typeColors[item.type])}>{item.type}</span>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">{item.details}</p>
                  <p className="text-xs text-gray-400">{item.date}</p>
                </div>
                <div className="flex gap-1 ml-4">
                  <button onClick={() => openEdit(item)} className="text-gray-400 hover:text-indigo-600 dark:hover:text-indigo-400 p-1"><Pencil size={16} /></button>
                  <button onClick={() => handleDelete(item.id)} className="text-gray-400 hover:text-red-600 dark:hover:text-red-400 p-1"><Trash2 size={16} /></button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {totalPages > 1 && (
        <div className="flex justify-center gap-2">
          {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => (
            <button key={p} onClick={() => setPage(p)} className={cn('px-3 py-1 rounded text-sm font-medium', p === page ? 'bg-indigo-600 text-white' : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-gray-600')}>{p}</button>
          ))}
        </div>
      )}

      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 w-full max-w-lg p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">{editingId ? 'Edit Feedback' : 'New Feedback'}</h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"><X size={20} /></button>
            </div>
            {error && <div className="bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 text-sm p-3 rounded-lg mb-4">{error}</div>}
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Subject</label>
                <input type="text" value={form.subject} onChange={(e) => setForm((f) => ({ ...f, subject: e.target.value }))} required className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Type</label>
                <select value={form.type} onChange={(e) => setForm((f) => ({ ...f, type: e.target.value as FeedbackEntry['type'] }))} className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white">
                  {feedbackTypes.map((t) => <option key={t} value={t}>{t}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Details</label>
                <textarea value={form.details} onChange={(e) => setForm((f) => ({ ...f, details: e.target.value }))} required rows={4} className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Date</label>
                <input type="date" value={form.date} onChange={(e) => setForm((f) => ({ ...f, date: e.target.value }))} required className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white" />
              </div>
              <div className="flex justify-end gap-3 pt-2">
                <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 text-sm font-medium">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium transition-colors">{editingId ? 'Update' : 'Create'}</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
