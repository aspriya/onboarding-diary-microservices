import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Users, ChevronRight, ArrowLeft } from 'lucide-react';

interface RecruitSummary {
  id: string;
  name: string;
  email: string;
  department: string | null;
  start_date: string | null;
  tasks_completed: number;
  tasks_total: number;
  issues_open: number;
  checklist_progress: number;
}

interface RecruitDashboard {
  user: { id: string; name: string; email: string };
  tasks: { total: number; completed: number; in_progress: number };
  issues: { total: number; open: number; resolved: number };
  feedback: { total: number };
  notes: { total: number };
}

export default function ManagerPage() {
  const [recruits, setRecruits] = useState<RecruitSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedRecruit, setSelectedRecruit] = useState<string | null>(null);
  const [recruitDashboard, setRecruitDashboard] = useState<RecruitDashboard | null>(null);
  const [dashLoading, setDashLoading] = useState(false);

  useEffect(() => {
    const load = async () => {
      try {
        const res = await api.get<RecruitSummary[]>('/manager/recruits');
        setRecruits(res);
      } catch {
        setRecruits([]);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const viewRecruit = async (id: string) => {
    setSelectedRecruit(id);
    setDashLoading(true);
    try {
      const res = await api.get<RecruitDashboard>(`/manager/recruits/${id}/dashboard`);
      setRecruitDashboard(res);
    } catch {
      setRecruitDashboard(null);
    } finally {
      setDashLoading(false);
    }
  };

  if (selectedRecruit && recruitDashboard) {
    return (
      <div className="space-y-6">
        <button
          onClick={() => { setSelectedRecruit(null); setRecruitDashboard(null); }}
          className="flex items-center gap-2 text-indigo-600 dark:text-indigo-400 hover:underline text-sm"
        >
          <ArrowLeft size={16} /> Back to recruits
        </button>

        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
          {recruitDashboard.user.name}&apos;s Dashboard
        </h2>
        <p className="text-sm text-gray-500 dark:text-gray-400">{recruitDashboard.user.email}</p>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">{recruitDashboard.tasks.total}</p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Tasks</p>
            <p className="text-xs text-gray-400 mt-1">{recruitDashboard.tasks.completed} completed</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">{recruitDashboard.issues.total}</p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Issues</p>
            <p className="text-xs text-gray-400 mt-1">{recruitDashboard.issues.open} open</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">{recruitDashboard.feedback.total}</p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Feedback</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">{recruitDashboard.notes.total}</p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Notes</p>
          </div>
        </div>
      </div>
    );
  }

  if (dashLoading) {
    return <div className="flex justify-center py-12"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" /></div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Users size={28} className="text-indigo-600 dark:text-indigo-400" />
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Recruit Management</h2>
      </div>

      {loading ? (
        <div className="flex justify-center py-12"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" /></div>
      ) : recruits.length === 0 ? (
        <div className="text-center py-12 text-gray-500 dark:text-gray-400">No recruits found</div>
      ) : (
        <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 dark:bg-gray-700/50">
                <tr>
                  <th className="text-left px-4 py-3 font-medium text-gray-700 dark:text-gray-300">Name</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-700 dark:text-gray-300">Department</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-700 dark:text-gray-300">Tasks</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-700 dark:text-gray-300">Open Issues</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-700 dark:text-gray-300">Progress</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-700 dark:text-gray-300"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-700">
                {recruits.map((recruit) => (
                  <tr key={recruit.id} className="hover:bg-gray-50 dark:hover:bg-gray-700/30">
                    <td className="px-4 py-3">
                      <p className="font-medium text-gray-900 dark:text-white">{recruit.name}</p>
                      <p className="text-xs text-gray-500 dark:text-gray-400">{recruit.email}</p>
                    </td>
                    <td className="px-4 py-3 text-gray-600 dark:text-gray-400">{recruit.department || '—'}</td>
                    <td className="px-4 py-3 text-gray-600 dark:text-gray-400">{recruit.tasks_completed}/{recruit.tasks_total}</td>
                    <td className="px-4 py-3 text-gray-600 dark:text-gray-400">{recruit.issues_open}</td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <div className="w-24 bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                          <div className="bg-indigo-600 h-2 rounded-full" style={{ width: `${recruit.checklist_progress}%` }} />
                        </div>
                        <span className="text-xs text-gray-500">{recruit.checklist_progress}%</span>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <button onClick={() => viewRecruit(recruit.id)} className="text-indigo-600 dark:text-indigo-400 hover:underline">
                        <ChevronRight size={18} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
