import React, { useState, useMemo } from 'react';
import { LineChart, Line, AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Mail, MousePointer, Users, TrendingUp, TrendingDown, AlertTriangle, CheckCircle, Target, DollarSign, UserMinus, Clock } from 'lucide-react';

// Sample data - in production, this comes from Mailchimp API
const monthlyData = [
  { month: 'Jan', sent: 45000, opens: 11250, clicks: 1575, conversions: 315, revenue: 15750, unsubscribes: 90 },
  { month: 'Feb', sent: 48000, opens: 12480, clicks: 1824, conversions: 365, revenue: 18250, unsubscribes: 96 },
  { month: 'Mar', sent: 52000, opens: 14560, clicks: 2184, conversions: 437, revenue: 21850, unsubscribes: 104 },
  { month: 'Apr', sent: 55000, opens: 16500, clicks: 2475, conversions: 495, revenue: 24750, unsubscribes: 110 },
  { month: 'May', sent: 58000, opens: 18560, clicks: 2900, conversions: 580, revenue: 29000, unsubscribes: 116 },
  { month: 'Jun', sent: 62000, opens: 21080, clicks: 3410, conversions: 682, revenue: 34100, unsubscribes: 124 },
];

const campaignPerformance = [
  { name: 'Welcome Series', openRate: 0.42, clickRate: 0.12, conversionRate: 0.08, revenue: 8500 },
  { name: 'Nurture Flow', openRate: 0.35, clickRate: 0.08, conversionRate: 0.04, revenue: 12300 },
  { name: 'Promotional', openRate: 0.28, clickRate: 0.15, conversionRate: 0.06, revenue: 45600 },
  { name: 'Re-engagement', openRate: 0.18, clickRate: 0.05, conversionRate: 0.02, revenue: 3200 },
  { name: 'Abandoned Cart', openRate: 0.45, clickRate: 0.22, conversionRate: 0.12, revenue: 28400 },
];

const segmentPerformance = [
  { segment: 'VIP Customers', size: 2500, openRate: 0.52, clickRate: 0.18, value: 125000 },
  { segment: 'Engaged', size: 15000, openRate: 0.38, clickRate: 0.09, value: 180000 },
  { segment: 'New Subscribers', size: 8000, openRate: 0.45, clickRate: 0.12, value: 48000 },
  { segment: 'At Risk', size: 5000, openRate: 0.15, clickRate: 0.03, value: 25000 },
  { segment: 'Inactive', size: 12000, openRate: 0.08, clickRate: 0.01, value: 12000 },
];

const abTestResults = [
  { test: 'Subject Line A vs B', winner: 'B', lift: '+23%', metric: 'Open Rate', confidence: '98%' },
  { test: 'CTA Color', winner: 'Orange', lift: '+15%', metric: 'Click Rate', confidence: '95%' },
  { test: 'Send Time', winner: '10 AM', lift: '+18%', metric: 'Open Rate', confidence: '97%' },
  { test: 'From Name', winner: 'Personal', lift: '+12%', metric: 'Open Rate', confidence: '92%' },
];

const industryBenchmarks = {
  openRate: 0.213,
  clickRate: 0.027,
  conversionRate: 0.04,
  unsubscribeRate: 0.002,
};

const COLORS = ['#6366f1', '#8b5cf6', '#a855f7', '#d946ef', '#ec4899', '#f43f5e'];

export default function EmailPerformanceDashboard() {
  const [selectedPeriod, setSelectedPeriod] = useState('6m');
  const [activeTab, setActiveTab] = useState('overview');

  const metrics = useMemo(() => {
    const totalSent = monthlyData.reduce((acc, m) => acc + m.sent, 0);
    const totalOpens = monthlyData.reduce((acc, m) => acc + m.opens, 0);
    const totalClicks = monthlyData.reduce((acc, m) => acc + m.clicks, 0);
    const totalConversions = monthlyData.reduce((acc, m) => acc + m.conversions, 0);
    const totalRevenue = monthlyData.reduce((acc, m) => acc + m.revenue, 0);

    return {
      openRate: totalOpens / totalSent,
      clickRate: totalClicks / totalSent,
      conversionRate: totalConversions / totalSent,
      totalRevenue,
    };
  }, []);

  const MetricCard = ({ title, value, icon: Icon, trend, target, color }) => {
    const isPositive = trend > 0;
    const meetsTarget = parseFloat(value) >= target;
    
    return (
      <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
        <div className="flex items-start justify-between mb-4">
          <div className={`p-3 rounded-xl ${color}`}>
            <Icon className="w-6 h-6 text-white" />
          </div>
          {meetsTarget ? (
            <span className="flex items-center gap-1 text-xs font-medium text-emerald-600 bg-emerald-50 px-2 py-1 rounded-full">
              <CheckCircle className="w-3 h-3" /> Target Met
            </span>
          ) : (
            <span className="flex items-center gap-1 text-xs font-medium text-amber-600 bg-amber-50 px-2 py-1 rounded-full">
              <Target className="w-3 h-3" /> Below target
            </span>
          )}
        </div>
        <div className="space-y-1">
          <p className="text-sm font-medium text-gray-500">{title}</p>
          <p className="text-3xl font-bold text-gray-900">{value}</p>
          <div className="flex items-center gap-2">
            <span className={`flex items-center gap-1 text-sm font-medium ${isPositive ? 'text-emerald-600' : 'text-red-500'}`}>
              {isPositive ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
              {isPositive ? '+' : ''}{trend}%
            </span>
            <span className="text-xs text-gray-400">vs last month</span>
          </div>
        </div>
      </div>
    );
  };

  const ComplianceCard = ({ title, value, threshold, unit }) => {
    const isHealthy = value < threshold;
    
    return (
      <div className={`p-4 rounded-xl border-2 ${isHealthy ? 'border-emerald-200 bg-emerald-50' : 'border-red-200 bg-red-50'}`}>
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-700">{title}</span>
          {isHealthy ? (
            <CheckCircle className="w-5 h-5 text-emerald-500" />
          ) : (
            <AlertTriangle className="w-5 h-5 text-red-500" />
          )}
        </div>
        <div className="flex items-baseline gap-2">
          <span className={`text-2xl font-bold ${isHealthy ? 'text-emerald-700' : 'text-red-700'}`}>
            {(value * 100).toFixed(2)}{unit}
          </span>
          <span className="text-sm text-gray-500">/ {(threshold * 100).toFixed(2)}{unit} max</span>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-indigo-50 p-8">
      <div className="max-w-7xl mx-auto space-y-8">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Email Performance Dashboard</h1>
            <p className="text-gray-500 mt-1">Monthly analytics and campaign insights</p>
          </div>
          <div className="flex items-center gap-3">
            <select 
              value={selectedPeriod}
              onChange={(e) => setSelectedPeriod(e.target.value)}
              className="px-4 py-2 bg-white border border-gray-200 rounded-xl text-sm font-medium text-gray-700 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="1m">Last Month</option>
              <option value="3m">Last 3 Months</option>
              <option value="6m">Last 6 Months</option>
              <option value="1y">Last Year</option>
            </select>
            <button className="px-4 py-2 bg-indigo-600 text-white rounded-xl text-sm font-medium hover:bg-indigo-700 transition-colors">
              Export Report
            </button>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex gap-2 p-1 bg-gray-100 rounded-xl w-fit">
          {['overview', 'campaigns', 'segments', 'tests'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                activeTab === tab 
                  ? 'bg-white text-gray-900 shadow-sm' 
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </button>
          ))}
        </div>

        {activeTab === 'overview' && (
          <>
            {/* Key Metrics */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <MetricCard
                title="Open Rate"
                value={`${(metrics.openRate * 100).toFixed(1)}%`}
                icon={Mail}
                trend={12.5}
                target={industryBenchmarks.openRate * 1.3}
                color="bg-indigo-500"
              />
              <MetricCard
                title="Click Rate"
                value={`${(metrics.clickRate * 100).toFixed(2)}%`}
                icon={MousePointer}
                trend={18.2}
                target={industryBenchmarks.clickRate * 1.5}
                color="bg-violet-500"
              />
              <MetricCard
                title="Conversion Rate"
                value={`${(metrics.conversionRate * 100).toFixed(2)}%`}
                icon={Target}
                trend={8.7}
                target={industryBenchmarks.conversionRate}
                color="bg-fuchsia-500"
              />
              <MetricCard
                title="Email Revenue"
                value={`$${(metrics.totalRevenue / 1000).toFixed(1)}K`}
                icon={DollarSign}
                trend={22.4}
                target={100}
                color="bg-emerald-500"
              />
            </div>

            {/* Charts Row */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Engagement Trend */}
              <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Engagement Trend</h3>
                <ResponsiveContainer width="100%" height={280}>
                  <AreaChart data={monthlyData}>
                    <defs>
                      <linearGradient id="openGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                      </linearGradient>
                      <linearGradient id="clickGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis dataKey="month" stroke="#94a3b8" fontSize={12} />
                    <YAxis stroke="#94a3b8" fontSize={12} />
                    <Tooltip contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '12px' }} />
                    <Legend />
                    <Area type="monotone" dataKey="opens" stroke="#6366f1" fill="url(#openGradient)" strokeWidth={2} name="Opens" />
                    <Area type="monotone" dataKey="clicks" stroke="#8b5cf6" fill="url(#clickGradient)" strokeWidth={2} name="Clicks" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>

              {/* Revenue Attribution */}
              <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Revenue by Campaign Type</h3>
                <ResponsiveContainer width="100%" height={280}>
                  <PieChart>
                    <Pie
                      data={campaignPerformance}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={4}
                      dataKey="revenue"
                      nameKey="name"
                    >
                      {campaignPerformance.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value) => [`$${value.toLocaleString()}`, 'Revenue']} contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '12px' }} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Compliance & Health */}
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold text-gray-900">List Health & Compliance</h3>
                <span className="flex items-center gap-2 text-sm font-medium text-emerald-600 bg-emerald-50 px-3 py-1 rounded-full">
                  <CheckCircle className="w-4 h-4" /> All metrics healthy
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <ComplianceCard title="Bounce Rate" value={0.015} threshold={0.02} unit="%" />
                <ComplianceCard title="Complaint Rate" value={0.0008} threshold={0.001} unit="%" />
                <ComplianceCard title="Unsubscribe Rate" value={0.002} threshold={0.005} unit="%" />
                <ComplianceCard title="Spam Score" value={0.12} threshold={0.50} unit="" />
              </div>
            </div>

            {/* Monthly Trend Bar Chart */}
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Monthly Performance</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={monthlyData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="month" stroke="#94a3b8" fontSize={12} />
                  <YAxis stroke="#94a3b8" fontSize={12} />
                  <Tooltip contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '12px' }} />
                  <Legend />
                  <Bar dataKey="sent" fill="#6366f1" name="Sent" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="conversions" fill="#10b981" name="Conversions" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </>
        )}

        {activeTab === 'campaigns' && (
          <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <h3 className="text-lg font-semibold text-gray-900 mb-6">Campaign Performance</h3>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-100">
                    <th className="text-left py-3 px-4 text-sm font-semibold text-gray-600">Campaign</th>
                    <th className="text-right py-3 px-4 text-sm font-semibold text-gray-600">Open Rate</th>
                    <th className="text-right py-3 px-4 text-sm font-semibold text-gray-600">Click Rate</th>
                    <th className="text-right py-3 px-4 text-sm font-semibold text-gray-600">Conv. Rate</th>
                    <th className="text-right py-3 px-4 text-sm font-semibold text-gray-600">Revenue</th>
                    <th className="text-right py-3 px-4 text-sm font-semibold text-gray-600">vs Benchmark</th>
                  </tr>
                </thead>
                <tbody>
                  {campaignPerformance.map((campaign, index) => {
                    const vsAvg = ((campaign.openRate / industryBenchmarks.openRate) - 1) * 100;
                    return (
                      <tr key={index} className="border-b border-gray-50 hover:bg-gray-50 transition-colors">
                        <td className="py-4 px-4">
                          <div className="flex items-center gap-3">
                            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: COLORS[index] }} />
                            <span className="font-medium text-gray-900">{campaign.name}</span>
                          </div>
                        </td>
                        <td className="text-right py-4 px-4 font-medium text-gray-700">{(campaign.openRate * 100).toFixed(1)}%</td>
                        <td className="text-right py-4 px-4 font-medium text-gray-700">{(campaign.clickRate * 100).toFixed(1)}%</td>
                        <td className="text-right py-4 px-4 font-medium text-gray-700">{(campaign.conversionRate * 100).toFixed(1)}%</td>
                        <td className="text-right py-4 px-4 font-bold text-gray-900">${campaign.revenue.toLocaleString()}</td>
                        <td className="text-right py-4 px-4">
                          <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${vsAvg >= 0 ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'}`}>
                            {vsAvg >= 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                            {vsAvg >= 0 ? '+' : ''}{vsAvg.toFixed(0)}%
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {activeTab === 'segments' && (
          <div className="space-y-6">
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
              <h3 className="text-lg font-semibold text-gray-900 mb-6">Segment Performance</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {segmentPerformance.map((segment, index) => (
                  <div key={index} className="p-5 border border-gray-100 rounded-xl hover:border-indigo-200 hover:shadow-sm transition-all">
                    <div className="flex items-start justify-between mb-4">
                      <div>
                        <h4 className="font-semibold text-gray-900">{segment.segment}</h4>
                        <p className="text-sm text-gray-500">{segment.size.toLocaleString()} subscribers</p>
                      </div>
                      <Users className="w-5 h-5 text-gray-400" />
                    </div>
                    <div className="space-y-3">
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-gray-500">Open Rate</span>
                        <span className="font-medium text-gray-700">{(segment.openRate * 100).toFixed(1)}%</span>
                      </div>
                      <div className="w-full bg-gray-100 rounded-full h-2">
                        <div className="bg-indigo-500 h-2 rounded-full transition-all" style={{ width: `${segment.openRate * 100}%` }} />
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-gray-500">Click Rate</span>
                        <span className="font-medium text-gray-700">{(segment.clickRate * 100).toFixed(1)}%</span>
                      </div>
                      <div className="flex justify-between items-center pt-2 border-t border-gray-100">
                        <span className="text-sm text-gray-500">LTV</span>
                        <span className="font-bold text-emerald-600">${segment.value.toLocaleString()}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Segment Distribution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={segmentPerformance} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis type="number" stroke="#94a3b8" fontSize={12} />
                  <YAxis dataKey="segment" type="category" stroke="#94a3b8" fontSize={12} width={120} />
                  <Tooltip contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '12px' }} />
                  <Bar dataKey="size" fill="#6366f1" name="Subscribers" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {activeTab === 'tests' && (
          <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-gray-900">A/B Test Results</h3>
              <button className="px-4 py-2 text-sm font-medium text-indigo-600 bg-indigo-50 rounded-xl hover:bg-indigo-100 transition-colors">
                + New Test
              </button>
            </div>
            <div className="space-y-4">
              {abTestResults.map((test, index) => (
                <div key={index} className="p-5 border border-gray-100 rounded-xl hover:border-indigo-200 transition-all">
                  <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                    <div>
                      <h4 className="font-semibold text-gray-900">{test.test}</h4>
                      <p className="text-sm text-gray-500">Optimizing for {test.metric}</p>
                    </div>
                    <div className="flex items-center gap-6">
                      <div className="text-center">
                        <p className="text-xs text-gray-500 uppercase tracking-wide">Winner</p>
                        <p className="font-semibold text-gray-900">{test.winner}</p>
                      </div>
                      <div className="text-center">
                        <p className="text-xs text-gray-500 uppercase tracking-wide">Lift</p>
                        <p className="font-bold text-emerald-600">{test.lift}</p>
                      </div>
                      <div className="text-center">
                        <p className="text-xs text-gray-500 uppercase tracking-wide">Confidence</p>
                        <p className="font-semibold text-gray-700">{test.confidence}</p>
                      </div>
                      <span className="px-3 py-1 bg-emerald-50 text-emerald-700 text-xs font-medium rounded-full">
                        Completed
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="text-center text-sm text-gray-400 pt-4">
          <p>Email Marketing Automation Dashboard • Data refreshes every 15 minutes</p>
        </div>
      </div>
    </div>
  );
}
