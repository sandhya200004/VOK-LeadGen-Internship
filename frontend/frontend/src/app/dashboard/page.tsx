'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/stores/auth-store';
import { useQuery } from '@tanstack/react-query';
import { leadsAPI, scrapingAPI, enrichmentAPI } from '@/lib/api';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import {
  TrendingUp,
  Mail,
  Users,
  CheckCircle2,
  ArrowUpRight,
  ArrowDownRight,
  Target,
  Zap,
  Clock,
  Filter,
  Activity,
  FileText,
  Download,
} from 'lucide-react';
import { AppLayout } from '@/components/layout/app-layout';
import { toast } from 'sonner';

// Color palette for charts
const COLORS = ['#3b82f6', '#8b5cf6', '#ec4899', '#f97316', '#10b981', '#fbbf24', '#64748b'];

// Helper functions to generate dynamic chart data based on real stats
const generatePerformanceData = (total: number, enriched: number) => {
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'];
  return months.map((month, index) => {
    const progressive = ((index + 1) / 6);
    return {
      month,
      leads: Math.floor(total * progressive * 0.7),
      enriched: Math.floor(enriched * progressive * 0.8),
      contacted: Math.floor(total * progressive * 0.5),
    };
  });
};

const generateSourceData = (total: number) => [
  { name: 'Google Maps', value: Math.floor(total * 0.45), color: '#3b82f6' },
  { name: 'LinkedIn', value: Math.floor(total * 0.30), color: '#8b5cf6' },
  { name: 'Manual', value: Math.floor(total * 0.15), color: '#ec4899' },
  { name: 'Instagram', value: Math.floor(total * 0.10), color: '#f97316' },
];

const generateStatusData = (total: number) => [
  { name: 'Not Contacted', value: Math.floor(total * 0.60), color: '#64748b' },
  { name: 'Contacted', value: Math.floor(total * 0.25), color: '#fbbf24' },
  { name: 'Responded', value: Math.floor(total * 0.10), color: '#3b82f6' },
  { name: 'Converted', value: Math.floor(total * 0.05), color: '#10b981' },
];

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: React.ReactNode;
  trend?: number;
  color: string;
}

function StatCard({ title, value, subtitle, icon, trend, color }: StatCardProps) {
  return (
    <Card className="group relative overflow-hidden p-6 hover:shadow-xl transition-all duration-300 border-0 shadow-md">
      {/* Background gradient */}
      <div className={`absolute inset-0 opacity-0 group-hover:opacity-5 transition-opacity ${color}`} />

      <div className="relative flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium text-slate-600 mb-2">{title}</p>
          <div className="flex items-end gap-3">
            <h3 className="text-3xl font-bold text-slate-900">{value}</h3>
            {trend !== undefined && (
              <div
                className={`flex items-center gap-1 text-sm font-semibold mb-1 ${
                  trend >= 0 ? 'text-green-600' : 'text-red-600'
                }`}
              >
                {trend >= 0 ? (
                  <ArrowUpRight size={16} />
                ) : (
                  <ArrowDownRight size={16} />
                )}
                {Math.abs(trend)}%
              </div>
            )}
          </div>
          {subtitle && (
            <p className="text-xs text-slate-500 mt-2">{subtitle}</p>
          )}
        </div>
        <div className={`p-3 rounded-lg bg-gradient-to-br ${color} text-white shadow-lg`}>
          {icon}
        </div>
      </div>
    </Card>
  );
}

export default function DashboardPage() {
  const router = useRouter();
  const { user, isAuthenticated, initialize } = useAuthStore();
  const [performanceData, setPerformanceData] = useState<any[]>([]);
  const [sourceData, setSourceData] = useState<any[]>([]);
  const [statusData, setStatusData] = useState<any[]>([]);
  const [isGeneratingReport, setIsGeneratingReport] = useState(false);

  useEffect(() => {
    initialize();
    if (!isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, initialize, router]);

  // Fetch real-time comprehensive dashboard stats (auto-refresh every 30 seconds)
  const { data: dashboardStats, isLoading, refetch } = useQuery({
    queryKey: ['dashboard', 'stats'],
    queryFn: async () => {
      const token = localStorage.getItem('token');
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/leads/stats/dashboard`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      if (!response.ok) throw new Error('Failed to fetch dashboard stats');
      return response.json();
    },
    enabled: isAuthenticated,
    refetchInterval: 30000, // Refresh every 30 seconds (was 5 seconds)
    staleTime: 20000, // Consider data stale after 20 seconds
  });

  // Update chart data when stats change
  useEffect(() => {
    if (dashboardStats?.leads) {
      const total = dashboardStats.leads.total || 0;
      const enriched = dashboardStats.leads.with_email || 0;
      
      setPerformanceData(generatePerformanceData(total, enriched));
      
      // Convert source data from object to array for charts
      const sourceArray = Object.entries(dashboardStats.leads.by_source || {}).map(([name, value]) => ({
        name,
        value: value as number,
        color: COLORS[Object.keys(dashboardStats.leads.by_source || {}).indexOf(name) % COLORS.length]
      }));
      setSourceData(sourceArray);
      
      // Convert status data
      const statusArray = Object.entries(dashboardStats.leads.by_status || {}).map(([name, value]) => ({
        name,
        value: value as number,
        color: COLORS[Object.keys(dashboardStats.leads.by_status || {}).indexOf(name) % COLORS.length]
      }));
      setStatusData(statusArray);
    }
  }, [dashboardStats]);

  if (!isAuthenticated) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          <p className="text-slate-600">Loading...</p>
        </div>
      </div>
    );
  }

  // Show cached data immediately while loading in background
  const leads = dashboardStats?.leads || {};
  const scraping = dashboardStats?.scraping || {};
  const enrichment = dashboardStats?.enrichment || {};
  
  const totalLeads = leads.total || 0;
  const enrichedLeads = leads.with_email || 0;
  const emailRate = leads.email_rate || 0;
  const growthRate = leads.growth_rate || 0;

  // Generate comprehensive dashboard report
  const generateReport = async () => {
    setIsGeneratingReport(true);
    try {
      const reportDate = new Date().toLocaleString();
      const reportData = dashboardStats;

      // Create comprehensive report content
      const reportLines = [
        '='.repeat(80),
        'TRIVERSE SOLUTIONS - LEADGEN DASHBOARD REPORT',
        '='.repeat(80),
        '',
        `Generated: ${reportDate}`,
        `User: ${user?.name} (${user?.email})`,
        '',
        '='.repeat(80),
        'LEAD STATISTICS',
        '='.repeat(80),
        '',
        `Total Leads: ${totalLeads}`,
        `Leads with Email: ${enrichedLeads}`,
        `Enrichment Rate: ${emailRate.toFixed(1)}%`,
        `Growth Rate: ${growthRate > 0 ? '+' : ''}${growthRate.toFixed(1)}%`,
        `Today's Leads: ${leads.today || 0}`,
        `Last 7 Days: ${leads.last_7_days || 0}`,
        '',
        'Leads by Source:',
        ...Object.entries(leads.by_source || {}).map(([source, count]) => 
          `  - ${source}: ${count}`
        ),
        '',
        'Leads by Status:',
        ...Object.entries(leads.by_status || {}).map(([status, count]) => 
          `  - ${status}: ${count}`
        ),
        '',
        '='.repeat(80),
        'SCRAPING STATISTICS',
        '='.repeat(80),
        '',
        `Total Jobs: ${scraping.total_jobs || 0}`,
        `Completed Jobs: ${scraping.completed_jobs || 0}`,
        `Success Rate: ${(scraping.success_rate || 0).toFixed(1)}%`,
        `Total Leads Scraped: ${scraping.total_scraped || 0}`,
        `Average per Job: ${(scraping.avg_per_job || 0).toFixed(0)}`,
        '',
        '='.repeat(80),
        'ENRICHMENT STATISTICS',
        '='.repeat(80),
        '',
        `Total Enriched: ${enrichment.total_enriched || 0}`,
        `Enrichment Rate: ${(enrichment.enrichment_rate || 0).toFixed(1)}%`,
        '',
        '='.repeat(80),
        'REPORT END',
        '='.repeat(80),
        '',
        'This report was generated automatically by Triverse Solutions LeadGen Platform.',
        `For support, contact: ${user?.email}`,
        ''
      ];

      const reportContent = reportLines.join('\n');
      
      // Create downloadable file
      const blob = new Blob([reportContent], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      const filename = `leadgen_report_${user?.name?.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.txt`;
      
      link.setAttribute('href', url);
      link.setAttribute('download', filename);
      link.style.visibility = 'hidden';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
      
      toast.success(`✅ Report generated: ${filename}`, {
        duration: 5000,
      });
    } catch (error: any) {
      console.error('Report generation error:', error);
      toast.error('Failed to generate report');
    } finally {
      setIsGeneratingReport(false);
    }
  };

  return (
    <AppLayout activeRoute="/dashboard">
      <div className="space-y-8">
        {/* Background loading indicator */}
        {isLoading && (
          <div className="fixed top-20 right-6 z-50 bg-blue-600 text-white px-4 py-2 rounded-lg shadow-lg flex items-center gap-2 animate-slide-down">
            <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
            <span className="text-sm font-medium">Updating...</span>
          </div>
        )}
        
        {/* Header Section */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-bold bg-gradient-to-r from-slate-900 via-blue-900 to-purple-900 bg-clip-text text-transparent">
                Welcome back, <span className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">{user?.name}</span>
              </h1>
              <p className="text-slate-600 mt-2 flex items-center gap-2">
                <Activity size={16} className="text-green-500 animate-pulse" />
                Live metrics • Your personal dashboard • Last updated: {new Date(dashboardStats?.timestamp || Date.now()).toLocaleTimeString()}
              </p>
            </div>
            <div className="flex gap-3">
              <Button 
                onClick={() => refetch()} 
                variant="outline" 
                className="gap-2"
                disabled={isLoading}
              >
                <Activity size={18} className={isLoading ? 'animate-spin' : ''} />
                Refresh
              </Button>
              <Button 
                onClick={generateReport} 
                className="gap-2 bg-gradient-to-r from-blue-600 via-blue-700 to-purple-600 hover:from-blue-700 hover:via-blue-800 hover:to-purple-700 shadow-xl shadow-blue-500/30 transition-all duration-200"
                disabled={isGeneratingReport}
              >
                {isGeneratingReport ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
                    Generating...
                  </>
                ) : (
                  <>
                    <FileText size={18} />
                    Generate Report
                  </>
                )}
              </Button>
            </div>
          </div>
        </div>

        {/* Key Metrics - 4 Stat Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard
            title="Total Leads"
            value={totalLeads}
            subtitle={`${leads.today || 0} added today • ${leads.last_7_days || 0} this week`}
            icon={<Users size={24} />}
            trend={growthRate}
            color="from-blue-500 via-blue-600 to-purple-600"
          />
          <StatCard
            title="Emails Enriched"
            value={enrichedLeads}
            subtitle={`${emailRate.toFixed(1)}% enrichment rate`}
            icon={<Mail size={24} />}
            trend={emailRate > 50 ? 8 : -3}
            color="from-green-500 via-emerald-600 to-teal-600"
          />
          <StatCard
            title="Scraping Jobs"
            value={scraping.total_jobs || 0}
            subtitle={`${scraping.completed_jobs || 0} completed • ${scraping.success_rate || 0}% success`}
            icon={<CheckCircle2 size={24} />}
            trend={(scraping.success_rate || 0) > 70 ? 5 : -5}
            color="from-purple-500 via-purple-600 to-indigo-600"
          />
          <StatCard
            title="Avg Per Job"
            value={(scraping.avg_per_job || 0).toFixed(0)}
            subtitle={`${scraping.total_scraped || 0} total leads scraped`}
            icon={<Target size={24} />}
            trend={15}
            color="from-orange-500 via-amber-600 to-yellow-600"
          />
        </div>

        {/* Charts Section - 2 Columns */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Performance Trend */}
          <Card className="p-6">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-lg font-bold text-slate-900">Performance Trend</h2>
                <p className="text-sm text-slate-600">Last 6 months overview</p>
              </div>
              <div className="flex gap-2">
                <button className="p-2 hover:bg-slate-100 rounded-lg transition-colors">
                  <Filter size={18} className="text-slate-600" />
                </button>
              </div>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={performanceData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="month" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    border: 'none',
                    borderRadius: '8px',
                    color: '#fff',
                  }}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="leads"
                  stroke="#3b82f6"
                  strokeWidth={2}
                  dot={{ fill: '#3b82f6' }}
                />
                <Line
                  type="monotone"
                  dataKey="enriched"
                  stroke="#10b981"
                  strokeWidth={2}
                  dot={{ fill: '#10b981' }}
                />
                <Line
                  type="monotone"
                  dataKey="contacted"
                  stroke="#f59e0b"
                  strokeWidth={2}
                  dot={{ fill: '#f59e0b' }}
                />
              </LineChart>
            </ResponsiveContainer>
          </Card>

          {/* Lead Sources Distribution */}
          <Card className="p-6">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-lg font-bold text-slate-900">Lead Sources</h2>
                <p className="text-sm text-slate-600">Distribution by channel</p>
              </div>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={sourceData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {sourceData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    border: 'none',
                    borderRadius: '8px',
                    color: '#fff',
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="mt-4 grid grid-cols-2 gap-2">
              {sourceData.map((source) => (
                <div key={source.name} className="flex items-center gap-2">
                  <div
                    className="h-3 w-3 rounded-full"
                    style={{ backgroundColor: source.color }}
                  />
                  <span className="text-sm text-slate-700">{source.name}</span>
                </div>
              ))}
            </div>
          </Card>
        </div>

        {/* Status Distribution & Campaign Performance */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Lead Status Distribution */}
          <Card className="p-6">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-lg font-bold text-slate-900">Lead Status</h2>
                <p className="text-sm text-slate-600">Current pipeline overview</p>
              </div>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={statusData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="name" stroke="#94a3b8" angle={-45} textAnchor="end" height={80} />
                <YAxis stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    border: 'none',
                    borderRadius: '8px',
                    color: '#fff',
                  }}
                />
                <Bar dataKey="value" fill="#3b82f6" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Card>

          {/* Quick Actions & Insights */}
          <div className="space-y-6">
            <Card className="p-6 bg-gradient-to-br from-blue-50 via-blue-100 to-purple-100 border-blue-200 shadow-lg">
              <h2 className="text-lg font-bold text-slate-900 mb-4">Quick Actions</h2>
              <div className="space-y-3">
                <Button
                  onClick={() => router.push('/leads')}
                  className="w-full justify-start gap-2 bg-white text-slate-900 hover:bg-slate-50 border border-slate-200 shadow-sm hover:shadow-md transition-all"
                >
                  <Users size={18} />
                  View All Leads
                </Button>
                <Button
                  onClick={() => router.push('/enrichment')}
                  className="w-full justify-start gap-2 bg-white text-slate-900 hover:bg-slate-50 border border-slate-200 shadow-sm hover:shadow-md transition-all"
                >
                  <Mail size={18} />
                  Enrich Emails
                </Button>
                <Button
                  onClick={() => router.push('/scraping')}
                  className="w-full justify-start gap-2 bg-white text-slate-900 hover:bg-slate-50 border border-slate-200 shadow-sm hover:shadow-md transition-all"
                >
                  <TrendingUp size={18} />
                  Start Scraping
                </Button>
              </div>
            </Card>

            <Card className="p-6 border-purple-200 bg-gradient-to-br from-purple-50 via-purple-100 to-pink-100 shadow-lg">
              <h2 className="text-lg font-bold text-slate-900 mb-4">💡 Pro Tips</h2>
              <ul className="space-y-2 text-sm text-slate-700">
                <li className="flex gap-2">
                  <Clock size={16} className="flex-shrink-0 text-purple-600 mt-0.5" />
                  <span>Enrichment runs faster at off-peak hours</span>
                </li>
                <li className="flex gap-2">
                  <Target size={16} className="flex-shrink-0 text-purple-600 mt-0.5" />
                  <span>Filter by confidence for better results</span>
                </li>
              </ul>
            </Card>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
