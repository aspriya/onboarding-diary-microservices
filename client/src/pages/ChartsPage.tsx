import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import {
  PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  LineChart, Line, ResponsiveContainer, Legend,
} from 'recharts';

interface AnalyticsData {
  task_status: { name: string; value: number }[];
  task_category: { name: string; value: number }[];
  issue_severity: { name: string; value: number }[];
  feedback_type: { name: string; value: number }[];
  weekly_progress: { week: string; tasks: number; issues: number }[];
}

const COLORS = ['#6366f1', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'];

export default function ChartsPage() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const res = await api.get<AnalyticsData>('/analytics');
        setData(res);
      } catch {
        setData({
          task_status: [
            { name: 'NotStarted', value: 3 },
            { name: 'InProgress', value: 5 },
            { name: 'Completed', value: 8 },
            { name: 'Blocked', value: 1 },
          ],
          task_category: [
            { name: 'Learning', value: 4 },
            { name: 'Setup', value: 3 },
            { name: 'Meeting', value: 2 },
            { name: 'Documentation', value: 3 },
            { name: 'Development', value: 5 },
          ],
          issue_severity: [
            { name: 'Low', value: 4 },
            { name: 'Medium', value: 6 },
            { name: 'High', value: 3 },
            { name: 'Critical', value: 1 },
          ],
          feedback_type: [
            { name: 'Positive', value: 8 },
            { name: 'Suggestion', value: 5 },
            { name: 'Concern', value: 2 },
          ],
          weekly_progress: [
            { week: 'Week 1', tasks: 3, issues: 2 },
            { week: 'Week 2', tasks: 5, issues: 3 },
            { week: 'Week 3', tasks: 7, issues: 1 },
            { week: 'Week 4', tasks: 4, issues: 2 },
          ],
        });
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading || !data) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Analytics</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Task Status</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={data.task_status} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100} label>
                {data.task_status.map((_, idx) => (
                  <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Task Categories</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data.task_category}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#6366f1" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Issue Severity</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={data.issue_severity} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100} label>
                {data.issue_severity.map((_, idx) => (
                  <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Feedback Types</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data.feedback_type}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#22c55e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="lg:col-span-2 bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-5">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Weekly Progress</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={data.weekly_progress}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="week" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="tasks" stroke="#6366f1" strokeWidth={2} />
              <Line type="monotone" dataKey="issues" stroke="#ef4444" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
