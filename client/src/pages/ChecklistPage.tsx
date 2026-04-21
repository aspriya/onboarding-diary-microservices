import { useState, useEffect, useCallback } from 'react';
import { api } from '../lib/api';
import { useAuth } from '../contexts/AuthContext';
import type { ChecklistTemplate, AssignedChecklist } from '../types/models';
import { Plus, Trash2, X, CheckSquare, Square, GripVertical } from 'lucide-react';

export default function ChecklistPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === 'admin';
  const isManagerOrAdmin = user?.role === 'manager' || user?.role === 'admin';

  if (isAdmin) return <AdminChecklistView />;
  return <RecruitChecklistView isManagerOrAdmin={isManagerOrAdmin} />;
}

function RecruitChecklistView({ isManagerOrAdmin }: { isManagerOrAdmin: boolean }) {
  const [checklists, setChecklists] = useState<AssignedChecklist[]>([]);
  const [loading, setLoading] = useState(true);
  const [templates, setTemplates] = useState<ChecklistTemplate[]>([]);
  const [showAssign, setShowAssign] = useState(false);
  const [assignUserId, setAssignUserId] = useState('');
  const [assignTemplateId, setAssignTemplateId] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get<AssignedChecklist[]>('/checklists/assigned');
      setChecklists(res);
    } catch {
      setChecklists([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const toggleItem = async (checklistId: string, itemId: string, completed: boolean) => {
    try {
      await api.patch(`/checklists/assigned/${checklistId}/items/${itemId}`, { is_completed: !completed });
      load();
    } catch {
      // ignore
    }
  };

  const loadTemplates = async () => {
    try {
      const res = await api.get<ChecklistTemplate[]>('/checklists/templates');
      setTemplates(res);
    } catch {
      setTemplates([]);
    }
  };

  const openAssign = () => {
    loadTemplates();
    setAssignUserId('');
    setAssignTemplateId('');
    setShowAssign(true);
  };

  const handleAssign = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/checklists/assign', { user_id: assignUserId, template_id: assignTemplateId });
      setShowAssign(false);
      load();
    } catch {
      // ignore
    }
  };

  if (loading) {
    return <div className="flex justify-center py-12"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" /></div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">My Checklists</h2>
        {isManagerOrAdmin && (
          <button onClick={openAssign} className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium transition-colors">
            <Plus size={18} /> Assign Checklist
          </button>
        )}
      </div>

      {checklists.length === 0 ? (
        <div className="text-center py-12 text-gray-500 dark:text-gray-400">No checklists assigned</div>
      ) : (
        <div className="space-y-4">
          {checklists.map((cl) => {
            const completed = cl.items.filter((i) => i.is_completed).length;
            const total = cl.items.length;
            const pct = total > 0 ? Math.round((completed / total) * 100) : 0;
            return (
              <div key={cl.id} className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
                <div className="flex items-center justify-between mb-3">
                  <div>
                    <h3 className="font-semibold text-gray-900 dark:text-white">{cl.name}</h3>
                    {cl.description && <p className="text-sm text-gray-500 dark:text-gray-400">{cl.description}</p>}
                  </div>
                  <span className="text-sm font-medium text-indigo-600 dark:text-indigo-400">{pct}%</span>
                </div>
                <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2 mb-4">
                  <div className="bg-indigo-600 h-2 rounded-full transition-all" style={{ width: `${pct}%` }} />
                </div>
                <div className="space-y-2">
                  {cl.items
                    .sort((a, b) => a.sort_order - b.sort_order)
                    .map((item) => (
                      <button
                        key={item.id}
                        onClick={() => toggleItem(cl.id, item.id, item.is_completed)}
                        className="flex items-start gap-3 w-full text-left p-2 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors"
                      >
                        {item.is_completed ? (
                          <CheckSquare size={20} className="text-green-500 mt-0.5 flex-shrink-0" />
                        ) : (
                          <Square size={20} className="text-gray-400 mt-0.5 flex-shrink-0" />
                        )}
                        <div>
                          <p className={`text-sm font-medium ${item.is_completed ? 'text-gray-400 line-through' : 'text-gray-900 dark:text-white'}`}>
                            {item.title}
                          </p>
                          {item.description && (
                            <p className="text-xs text-gray-500 dark:text-gray-400">{item.description}</p>
                          )}
                        </div>
                      </button>
                    ))}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {showAssign && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 w-full max-w-md p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">Assign Checklist</h3>
              <button onClick={() => setShowAssign(false)} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"><X size={20} /></button>
            </div>
            <form onSubmit={handleAssign} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">User ID</label>
                <input type="text" value={assignUserId} onChange={(e) => setAssignUserId(e.target.value)} required className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Template</label>
                <select value={assignTemplateId} onChange={(e) => setAssignTemplateId(e.target.value)} required className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white">
                  <option value="">Select template...</option>
                  {templates.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
                </select>
              </div>
              <div className="flex justify-end gap-3">
                <button type="button" onClick={() => setShowAssign(false)} className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 text-sm font-medium">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium">Assign</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

function AdminChecklistView() {
  const [templates, setTemplates] = useState<ChecklistTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [items, setItems] = useState<{ title: string; description: string }[]>([]);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get<ChecklistTemplate[]>('/checklists/templates');
      setTemplates(res);
    } catch {
      setTemplates([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const openCreate = () => {
    setEditingId(null);
    setName('');
    setDescription('');
    setItems([{ title: '', description: '' }]);
    setError('');
    setShowModal(true);
  };

  const openEdit = (tpl: ChecklistTemplate) => {
    setEditingId(tpl.id);
    setName(tpl.name);
    setDescription(tpl.description || '');
    setItems(tpl.items.sort((a, b) => a.sort_order - b.sort_order).map((i) => ({ title: i.title, description: i.description || '' })));
    setError('');
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const payload = {
        name,
        description: description || null,
        items: items.filter((i) => i.title.trim()).map((i, idx) => ({ title: i.title, description: i.description || null, sort_order: idx })),
      };
      if (editingId) {
        await api.put(`/checklists/templates/${editingId}`, payload);
      } else {
        await api.post('/checklists/templates', payload);
      }
      setShowModal(false);
      load();
    } catch {
      setError('Failed to save template');
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this template?')) return;
    try { await api.delete(`/checklists/templates/${id}`); load(); } catch { /* ignore */ }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Checklist Templates</h2>
        <button onClick={openCreate} className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium transition-colors">
          <Plus size={18} /> New Template
        </button>
      </div>

      {loading ? (
        <div className="flex justify-center py-12"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" /></div>
      ) : templates.length === 0 ? (
        <div className="text-center py-12 text-gray-500 dark:text-gray-400">No templates yet</div>
      ) : (
        <div className="space-y-4">
          {templates.map((tpl) => (
            <div key={tpl.id} className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-semibold text-gray-900 dark:text-white">{tpl.name}</h3>
                  {tpl.description && <p className="text-sm text-gray-500 dark:text-gray-400">{tpl.description}</p>}
                  <p className="text-xs text-gray-400 mt-1">{tpl.items.length} items</p>
                </div>
                <div className="flex gap-2">
                  <button onClick={() => openEdit(tpl)} className="text-gray-400 hover:text-indigo-600 dark:hover:text-indigo-400"><GripVertical size={16} /></button>
                  <button onClick={() => handleDelete(tpl.id)} className="text-gray-400 hover:text-red-600 dark:hover:text-red-400"><Trash2 size={16} /></button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 w-full max-w-lg p-6 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">{editingId ? 'Edit Template' : 'New Template'}</h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"><X size={20} /></button>
            </div>
            {error && <div className="bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 text-sm p-3 rounded-lg mb-4">{error}</div>}
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Name</label>
                <input type="text" value={name} onChange={(e) => setName(e.target.value)} required className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Description</label>
                <textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={2} className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Items</label>
                <div className="space-y-2">
                  {items.map((item, idx) => (
                    <div key={idx} className="flex gap-2">
                      <input type="text" value={item.title} onChange={(e) => { const n = [...items]; n[idx] = { ...n[idx], title: e.target.value }; setItems(n); }} placeholder={`Item ${idx + 1}`} className="flex-1 px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white text-sm" />
                      <button type="button" onClick={() => setItems(items.filter((_, i) => i !== idx))} className="text-gray-400 hover:text-red-600 p-2"><Trash2 size={16} /></button>
                    </div>
                  ))}
                </div>
                <button type="button" onClick={() => setItems([...items, { title: '', description: '' }])} className="mt-2 text-sm text-indigo-600 dark:text-indigo-400 hover:underline">+ Add item</button>
              </div>
              <div className="flex justify-end gap-3 pt-2">
                <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 text-sm font-medium">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium">{editingId ? 'Update' : 'Create'}</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
