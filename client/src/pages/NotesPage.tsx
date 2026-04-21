import { useState, useEffect, useCallback } from 'react';
import { api } from '../lib/api';
import type { NoteEntry, PaginatedResponse } from '../types/models';
import { Plus, Pencil, Trash2, X, Tag } from 'lucide-react';
import { cn } from '../lib/cn';

interface NoteForm {
  title: string;
  content: string;
  tags: string;
  date: string;
}

const emptyForm: NoteForm = {
  title: '',
  content: '',
  tags: '',
  date: new Date().toISOString().split('T')[0],
};

export default function NotesPage() {
  const [notes, setNotes] = useState<NoteEntry[]>([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form, setForm] = useState<NoteForm>(emptyForm);
  const [filterTag, setFilterTag] = useState('');
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({ page: String(page), limit: '10' });
      if (filterTag) params.set('tag', filterTag);
      const res = await api.get<PaginatedResponse<NoteEntry>>(`/notes?${params}`);
      setNotes(res.data);
      setTotalPages(res.total_pages);
    } catch {
      setNotes([]);
    } finally {
      setLoading(false);
    }
  }, [page, filterTag]);

  useEffect(() => { load(); }, [load]);

  const openCreate = () => { setEditingId(null); setForm(emptyForm); setError(''); setShowModal(true); };

  const openEdit = (note: NoteEntry) => {
    setEditingId(note.id);
    setForm({ title: note.title, content: note.content || '', tags: note.tags.join(', '), date: note.date });
    setError('');
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const payload = {
        title: form.title,
        content: form.content || null,
        tags: form.tags.split(',').map((t) => t.trim()).filter(Boolean),
        date: form.date,
      };
      if (editingId) {
        await api.put(`/notes/${editingId}`, payload);
      } else {
        await api.post('/notes', payload);
      }
      setShowModal(false);
      load();
    } catch {
      setError('Failed to save note');
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this note?')) return;
    try { await api.delete(`/notes/${id}`); load(); } catch { /* ignore */ }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Notes</h2>
        <button onClick={openCreate} className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium transition-colors">
          <Plus size={18} /> New Note
        </button>
      </div>

      <div className="flex flex-wrap gap-3">
        <input
          type="text"
          value={filterTag}
          onChange={(e) => { setFilterTag(e.target.value); setPage(1); }}
          placeholder="Filter by tag..."
          className="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white text-sm"
        />
      </div>

      {loading ? (
        <div className="flex justify-center py-12"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" /></div>
      ) : notes.length === 0 ? (
        <div className="text-center py-12 text-gray-500 dark:text-gray-400">No notes found</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {notes.map((note) => (
            <div key={note.id} className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4">
              <div className="flex items-start justify-between mb-2">
                <h3 className="font-medium text-gray-900 dark:text-white">{note.title}</h3>
                <div className="flex gap-1 ml-2">
                  <button onClick={() => openEdit(note)} className="text-gray-400 hover:text-indigo-600 dark:hover:text-indigo-400 p-1"><Pencil size={16} /></button>
                  <button onClick={() => handleDelete(note.id)} className="text-gray-400 hover:text-red-600 dark:hover:text-red-400 p-1"><Trash2 size={16} /></button>
                </div>
              </div>
              {note.content && <p className="text-sm text-gray-600 dark:text-gray-400 mb-2 line-clamp-3">{note.content}</p>}
              {note.tags.length > 0 && (
                <div className="flex flex-wrap gap-1 mb-2">
                  {note.tags.map((tag) => (
                    <span key={tag} className="inline-flex items-center gap-1 px-2 py-0.5 bg-indigo-50 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400 rounded-full text-xs">
                      <Tag size={10} /> {tag}
                    </span>
                  ))}
                </div>
              )}
              <p className="text-xs text-gray-400">{note.date}</p>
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
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">{editingId ? 'Edit Note' : 'New Note'}</h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"><X size={20} /></button>
            </div>
            {error && <div className="bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 text-sm p-3 rounded-lg mb-4">{error}</div>}
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Title</label>
                <input type="text" value={form.title} onChange={(e) => setForm((f) => ({ ...f, title: e.target.value }))} required className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Content</label>
                <textarea value={form.content} onChange={(e) => setForm((f) => ({ ...f, content: e.target.value }))} rows={5} className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Tags <span className="text-gray-400">(comma separated)</span></label>
                <input type="text" value={form.tags} onChange={(e) => setForm((f) => ({ ...f, tags: e.target.value }))} placeholder="e.g. onboarding, setup, tips" className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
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
