import { useState } from 'react';
import { api } from '../lib/api';
import { Download, FileText, FileSpreadsheet } from 'lucide-react';

export default function ReportsPage() {
  const [loading, setLoading] = useState<string | null>(null);

  const downloadReport = async (type: 'tasks-csv' | 'issues-csv' | 'full-json') => {
    setLoading(type);
    try {
      const endpoint = `/reports/${type}`;
      const response = await fetch(`/api${endpoint}`, {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('token')}`,
        },
      });
      if (!response.ok) throw new Error('Download failed');

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;

      const extensions: Record<string, string> = {
        'tasks-csv': 'tasks.csv',
        'issues-csv': 'issues.csv',
        'full-json': 'full-report.json',
      };
      a.download = extensions[type];
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch {
      alert('Failed to download report. The API may not be available.');
    } finally {
      setLoading(null);
    }
  };

  const reports = [
    {
      id: 'tasks-csv' as const,
      title: 'Tasks Report',
      description: 'Download all your tasks as a CSV file',
      icon: <FileSpreadsheet size={24} />,
      color: 'bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400',
    },
    {
      id: 'issues-csv' as const,
      title: 'Issues Report',
      description: 'Download all your issues as a CSV file',
      icon: <FileSpreadsheet size={24} />,
      color: 'bg-amber-50 dark:bg-amber-900/30 text-amber-600 dark:text-amber-400',
    },
    {
      id: 'full-json' as const,
      title: 'Full Report',
      description: 'Download a complete JSON report with all data',
      icon: <FileText size={24} />,
      color: 'bg-purple-50 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400',
    },
  ];

  void api;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Reports</h2>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {reports.map((report) => (
          <div
            key={report.id}
            className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-6 flex flex-col items-center text-center"
          >
            <div className={`p-3 rounded-xl ${report.color} mb-4`}>
              {report.icon}
            </div>
            <h3 className="font-semibold text-gray-900 dark:text-white mb-1">{report.title}</h3>
            <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">{report.description}</p>
            <button
              onClick={() => downloadReport(report.id)}
              disabled={loading === report.id}
              className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-lg text-sm font-medium transition-colors"
            >
              <Download size={16} />
              {loading === report.id ? 'Downloading...' : 'Download'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
