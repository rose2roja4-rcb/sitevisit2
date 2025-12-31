import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import * as api from '../services/api';
import { toast } from 'sonner';
import { 
  FileText, 
  Receipt, 
  TrendingUp, 
  IndianRupee,
  ArrowUpRight,
  ArrowDownRight,
  Clock,
  CheckCircle2,
  XCircle,
  AlertCircle
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Link } from 'react-router-dom';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend
} from 'recharts';

const DashboardPage = () => {
  const { user, isLeadership, isFinance } = useAuth();
  const [stats, setStats] = useState(null);
  const [chartData, setChartData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    try {
      const [statsRes, chartRes] = await Promise.all([
        api.getDashboardStats(),
        api.getChartData()
      ]);
      setStats(statsRes.data);
      setChartData(chartRes.data);
    } catch (error) {
      console.error('Dashboard error:', error);
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const COLORS = ['#F97316', '#0EA5E9', '#10B981', '#F59E0B'];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-slate-900"></div>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Welcome Section */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="font-heading text-3xl font-bold text-slate-900 tracking-tight">
            Welcome back, {user?.name?.split(' ')[0]}
          </h1>
          <p className="text-slate-500 mt-1">Here's what's happening with your site visits</p>
        </div>
        <div className="flex gap-3">
          <Link to="/advance-requests">
            <Button className="bg-slate-900 hover:bg-slate-800" data-testid="new-advance-btn">
              <FileText size={16} className="mr-2" />
              New Advance Request
            </Button>
          </Link>
          <Link to="/final-claims">
            <Button variant="outline" data-testid="new-claim-btn">
              <Receipt size={16} className="mr-2" />
              New Final Claim
            </Button>
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <Card className="border-slate-200 hover:shadow-md transition-shadow" data-testid="kpi-advances">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-500 uppercase tracking-wider">Total Advances</p>
                  <p className="text-3xl font-bold text-slate-900 mt-1 font-heading">{stats?.advances?.total || 0}</p>
                  <div className="flex items-center gap-1 mt-2">
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-amber-100 text-amber-800">
                      <Clock size={12} className="mr-1" />
                      {stats?.advances?.pending || 0} pending
                    </span>
                  </div>
                </div>
                <div className="w-12 h-12 bg-orange-100 rounded-xl flex items-center justify-center">
                  <FileText className="w-6 h-6 text-orange-500" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <Card className="border-slate-200 hover:shadow-md transition-shadow" data-testid="kpi-claims">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-500 uppercase tracking-wider">Total Claims</p>
                  <p className="text-3xl font-bold text-slate-900 mt-1 font-heading">{stats?.claims?.total || 0}</p>
                  <div className="flex items-center gap-1 mt-2">
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-100 text-emerald-800">
                      <CheckCircle2 size={12} className="mr-1" />
                      {stats?.claims?.paid || 0} paid
                    </span>
                  </div>
                </div>
                <div className="w-12 h-12 bg-sky-100 rounded-xl flex items-center justify-center">
                  <Receipt className="w-6 h-6 text-sky-500" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <Card className="border-slate-200 hover:shadow-md transition-shadow" data-testid="kpi-advance-amount">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-500 uppercase tracking-wider">Advances Paid</p>
                  <p className="text-3xl font-bold text-slate-900 mt-1 font-heading">
                    ₹{((stats?.advances?.total_amount_paid || 0) / 1000).toFixed(1)}K
                  </p>
                  <div className="flex items-center gap-1 mt-2 text-emerald-600">
                    <ArrowUpRight size={14} />
                    <span className="text-xs font-medium">12% from last month</span>
                  </div>
                </div>
                <div className="w-12 h-12 bg-emerald-100 rounded-xl flex items-center justify-center">
                  <IndianRupee className="w-6 h-6 text-emerald-500" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <Card className="border-slate-200 hover:shadow-md transition-shadow" data-testid="kpi-claims-amount">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-500 uppercase tracking-wider">Claims Paid</p>
                  <p className="text-3xl font-bold text-slate-900 mt-1 font-heading">
                    ₹{((stats?.claims?.total_amount_paid || 0) / 1000).toFixed(1)}K
                  </p>
                  <div className="flex items-center gap-1 mt-2 text-emerald-600">
                    <ArrowUpRight size={14} />
                    <span className="text-xs font-medium">8% from last month</span>
                  </div>
                </div>
                <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center">
                  <TrendingUp className="w-6 h-6 text-purple-500" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Site Visits Chart */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <Card className="border-slate-200">
            <CardHeader>
              <CardTitle className="font-heading text-lg">Site Visits by Month</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData?.visits_by_month || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="month" tick={{ fontSize: 12, fill: '#64748B' }} />
                    <YAxis tick={{ fontSize: 12, fill: '#64748B' }} />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: '#fff', 
                        border: '1px solid #E2E8F0',
                        borderRadius: '8px',
                        boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                      }} 
                    />
                    <Bar dataKey="visits" fill="#0F172A" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Expenses Breakdown */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <Card className="border-slate-200">
            <CardHeader>
              <CardTitle className="font-heading text-lg">Expenses by Category</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={chartData?.expenses_by_category || []}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={2}
                      dataKey="amount"
                      nameKey="category"
                      label={({ category, percent }) => `${(percent * 100).toFixed(0)}%`}
                    >
                      {(chartData?.expenses_by_category || []).map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip 
                      formatter={(value) => [`₹${value.toLocaleString()}`, 'Amount']}
                      contentStyle={{ 
                        backgroundColor: '#fff', 
                        border: '1px solid #E2E8F0',
                        borderRadius: '8px'
                      }} 
                    />
                    <Legend 
                      verticalAlign="bottom" 
                      height={36}
                      formatter={(value) => <span className="text-sm text-slate-600">{value}</span>}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Top Performers & Status Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Top Performers */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7 }}
          className="lg:col-span-2"
        >
          <Card className="border-slate-200">
            <CardHeader>
              <CardTitle className="font-heading text-lg">Top Performers</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {(chartData?.top_performers || []).map((performer, index) => (
                  <div key={performer.name} className="flex items-center justify-between p-4 bg-slate-50 rounded-lg">
                    <div className="flex items-center gap-4">
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center font-bold text-white ${
                        index === 0 ? 'bg-orange-500' : index === 1 ? 'bg-sky-500' : 'bg-slate-400'
                      }`}>
                        {index + 1}
                      </div>
                      <div>
                        <p className="font-medium text-slate-900">{performer.name}</p>
                        <p className="text-sm text-slate-500">{performer.visits} visits this month</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold text-emerald-600">{performer.bookings} bookings</p>
                      <p className="text-xs text-slate-500">conversion rate: {((performer.bookings / performer.visits) * 100).toFixed(0)}%</p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Status Summary */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.8 }}
        >
          <Card className="border-slate-200">
            <CardHeader>
              <CardTitle className="font-heading text-lg">Quick Status</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between p-3 bg-amber-50 rounded-lg border border-amber-100">
                <div className="flex items-center gap-2">
                  <AlertCircle size={18} className="text-amber-500" />
                  <span className="text-sm font-medium text-amber-800">Pending Advances</span>
                </div>
                <span className="font-bold text-amber-900">{stats?.advances?.pending || 0}</span>
              </div>
              
              <div className="flex items-center justify-between p-3 bg-emerald-50 rounded-lg border border-emerald-100">
                <div className="flex items-center gap-2">
                  <CheckCircle2 size={18} className="text-emerald-500" />
                  <span className="text-sm font-medium text-emerald-800">Approved Advances</span>
                </div>
                <span className="font-bold text-emerald-900">{stats?.advances?.approved || 0}</span>
              </div>
              
              <div className="flex items-center justify-between p-3 bg-sky-50 rounded-lg border border-sky-100">
                <div className="flex items-center gap-2">
                  <Clock size={18} className="text-sky-500" />
                  <span className="text-sm font-medium text-sky-800">Pending Claims</span>
                </div>
                <span className="font-bold text-sky-900">{stats?.claims?.pending || 0}</span>
              </div>
              
              <div className="flex items-center justify-between p-3 bg-purple-50 rounded-lg border border-purple-100">
                <div className="flex items-center gap-2">
                  <IndianRupee size={18} className="text-purple-500" />
                  <span className="text-sm font-medium text-purple-800">Avg Cost/Visit</span>
                </div>
                <span className="font-bold text-purple-900">₹{(stats?.site_visits?.avg_cost || 0).toFixed(0)}</span>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* AI Analysis CTA for Leadership */}
      {(isLeadership || isFinance) && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.9 }}
        >
          <Card className="border-slate-200 bg-gradient-to-r from-slate-900 to-slate-800 text-white overflow-hidden">
            <CardContent className="p-8 flex flex-col md:flex-row items-center justify-between gap-6">
              <div>
                <h3 className="font-heading text-2xl font-bold mb-2">AI Team Performance Analysis</h3>
                <p className="text-slate-300 max-w-xl">
                  Get AI-powered insights on your team's performance, identify inactive members, 
                  and receive suggestions for better resource allocation.
                </p>
              </div>
              <Link to="/ai-analysis">
                <Button className="bg-orange-500 hover:bg-orange-600 text-white px-8" data-testid="ai-analysis-cta">
                  Analyze Teams
                  <ArrowUpRight size={16} className="ml-2" />
                </Button>
              </Link>
            </CardContent>
          </Card>
        </motion.div>
      )}
    </div>
  );
};

export default DashboardPage;
