import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { ListTodo, AlertTriangle, MessageSquare, StickyNote } from 'lucide-react';

interface DashboardSummary {
  tasks: { total: number; completed: number; in_progress: number };
  issues: { total: number; open: number; resolved: number };
  feedback: { total: number };
  notes: { total: number };
}

interface ActivityItem {
  id: string;
  type: string;
  title: string;
  timestamp: string;
  action: string;
}

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [activity, setActivity] = useState<ActivityItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [summaryRes, activityRes] = await Promise.all([
          api.get<DashboardSummary>('/dashboard/summary'),
          api.get<ActivityItem[]>('/dashboard/activity'),
        ]);
        setSummary(summaryRes);
        setActivity(activityRes);
      } catch {
        // API may not be available yet
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" />
      </div>
    );
  }

  const cards = [
    {
      label: 'Tasks',
      icon: <ListTodo size={24} />,
      value: summary?.tasks.total ?? 0,
      sub: `${summary?.tasks.completed ?? 0} completed, ${summary?.tasks.in_progress ?? 0} in progress`,
      color: 'bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400',
    },
    {
      label: 'Issues',
      icon: <AlertTriangle size={24} />,
      value: summary?.issues.total ?? 0,
      sub: `${summary?.issues.open ?? 0} open, ${summary?.issues.resolved ?? 0} resolved`,
      color: 'bg-amber-50 dark:bg-amber-900/30 text-amber-600 dark:text-amber-400',
    },
    {
      label: 'Feedback',
      icon: <MessageSquare size={24} />,
      value: summary?.feedback.total ?? 0,
      sub: 'Total entries',
      color: 'bg-green-50 dark:bg-green-900/30 text-green-600 dark:text-green-400',
    },
    {
      label: 'Notes',
      icon: <StickyNote size={24} />,
      value: summary?.notes.total ?? 0,
      sub: 'Total entries',
      color: 'bg-purple-50 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400',
    },
  ];

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Dashboard</h2>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((card) => (
          <div
            key={card.label}
            className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5"
          >
            <div className="flex items-center gap-3">
              <div className={`p-2 rounded-lg ${card.color}`}>{card.icon}</div>
              <div>
                <p className="text-2xl font-bold text-gray-900 dark:text-white">{card.value}</p>
                <p className="text-sm text-gray-500 dark:text-gray-400">{card.label}</p>
              </div>
            </div>
            <p className="mt-2 text-xs text-gray-500 dark:text-gray-400">{card.sub}</p>
          </div>
        ))}
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
          Recent Activity
        </h3>
        {activity.length === 0 ? (
          <p className="text-gray-500 dark:text-gray-400 text-sm">No recent activity</p>
        ) : (
          <div className="space-y-3">
            {activity.map((item) => (
              <div
                key={item.id}
                className="flex items-center justify-between py-2 border-b border-gray-100 dark:border-gray-700 last:border-0"
              >
                <div>
                  <p className="text-sm font-medium text-gray-900 dark:text-white">{item.title}</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400">
                    {item.action} &middot; {item.type}
                  </p>
                </div>
                <span className="text-xs text-gray-400">
                  {new Date(item.timestamp).toLocaleDateString()}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
