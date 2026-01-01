import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import * as api from '../services/api';
import { toast } from 'sonner';
import { motion } from 'framer-motion';
import { Brain, Sparkles, Calendar, Target, TrendingUp, Users, AlertTriangle, Lightbulb } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';

const AIAnalysisPage = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [formData, setFormData] = useState({
    start_date: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end_date: new Date().toISOString().split('T')[0],
    scope: 'company',
    scope_id: ''
  });

  const handleAnalyze = async () => {
    setLoading(true);
    try {
      const response = await api.analyzeTeam(formData);
      setAnalysis(response.data);
      toast.success('Analysis completed');
    } catch (error) {
      console.error('Analysis error:', error);
      toast.error(error.response?.data?.detail || 'Failed to run analysis');
    } finally {
      setLoading(false);
    }
  };

  const formatAnalysis = (text) => {
    if (!text) return [];
    const sections = text.split(/\d+\.\s+[A-Z\s]+:/g).filter(Boolean);
    const headers = text.match(/\d+\.\s+[A-Z\s]+:/g) || [];
    return headers.map((header, i) => ({
      title: header.replace(/^\d+\.\s+/, '').replace(/:$/, ''),
      content: sections[i]?.trim() || ''
    }));
  };

  const getSectionIcon = (title) => {
    if (title.includes('ACTIVITY')) return <TrendingUp className="w-5 h-5 text-sky-500" />;
    if (title.includes('PERFORMER')) return <Users className="w-5 h-5 text-emerald-500" />;
    if (title.includes('INACTIVE')) return <AlertTriangle className="w-5 h-5 text-amber-500" />;
    if (title.includes('EXPENSE')) return <Target className="w-5 h-5 text-purple-500" />;
    if (title.includes('SUGGESTION')) return <Lightbulb className="w-5 h-5 text-orange-500" />;
    return <Sparkles className="w-5 h-5 text-slate-500" />;
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="font-heading text-3xl font-bold text-slate-900 tracking-tight flex items-center gap-3">
          <Brain className="w-8 h-8 text-orange-500" />
          AI Team Performance Analysis
        </h1>
        <p className="text-slate-500 mt-1">Get AI-powered insights on your team's site visit performance</p>
      </div>

      {/* Analysis Form */}
      <Card className="border-slate-200">
        <CardHeader>
          <CardTitle className="font-heading text-lg">Analysis Parameters</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="space-y-2">
              <Label className="flex items-center gap-2"><Calendar size={14} /> Start Date</Label>
              <Input type="date" value={formData.start_date} onChange={(e) => setFormData({...formData, start_date: e.target.value})} data-testid="input-start-date" />
            </div>
            <div className="space-y-2">
              <Label className="flex items-center gap-2"><Calendar size={14} /> End Date</Label>
              <Input type="date" value={formData.end_date} onChange={(e) => setFormData({...formData, end_date: e.target.value})} data-testid="input-end-date" />
            </div>
            <div className="space-y-2">
              <Label className="flex items-center gap-2"><Target size={14} /> Scope</Label>
              <Select value={formData.scope} onValueChange={(v) => setFormData({...formData, scope: v})}>
                <SelectTrigger data-testid="select-scope"><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="company">Entire Company</SelectItem>
                  <SelectItem value="federation">Federation</SelectItem>
                  <SelectItem value="rbo">RBO</SelectItem>
                  <SelectItem value="rbu">RBU</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="flex items-end">
              <Button onClick={handleAnalyze} disabled={loading} className="w-full bg-orange-500 hover:bg-orange-600" data-testid="analyze-btn">
                {loading ? (
                  <><div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>Analyzing...</>
                ) : (
                  <><Sparkles size={16} className="mr-2" />Analyze Teams</>
                )}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Summary Stats */}
      {analysis?.summary && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Card className="border-slate-200">
            <CardContent className="p-4">
              <p className="text-xs text-slate-500 uppercase tracking-wider">Total Advances</p>
              <p className="text-2xl font-bold text-slate-900 mt-1">{analysis.summary.total_advances}</p>
            </CardContent>
          </Card>
          <Card className="border-slate-200">
            <CardContent className="p-4">
              <p className="text-xs text-slate-500 uppercase tracking-wider">Total Claims</p>
              <p className="text-2xl font-bold text-slate-900 mt-1">{analysis.summary.total_claims}</p>
            </CardContent>
          </Card>
          <Card className="border-slate-200">
            <CardContent className="p-4">
              <p className="text-xs text-slate-500 uppercase tracking-wider">Active Users</p>
              <p className="text-2xl font-bold text-emerald-600 mt-1">{analysis.summary.active_users}</p>
            </CardContent>
          </Card>
          <Card className="border-slate-200">
            <CardContent className="p-4">
              <p className="text-xs text-slate-500 uppercase tracking-wider">Inactive Users</p>
              <p className="text-2xl font-bold text-amber-600 mt-1">{analysis.summary.inactive_users}</p>
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* AI Analysis Results */}
      {analysis?.analysis && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
          <Card className="border-slate-200">
            <CardHeader className="bg-gradient-to-r from-slate-900 to-slate-800 text-white rounded-t-lg">
              <CardTitle className="font-heading flex items-center gap-2">
                <Brain size={20} />
                AI-Generated Insights
              </CardTitle>
            </CardHeader>
            <CardContent className="p-6">
              <div className="space-y-6">
                {formatAnalysis(analysis.analysis).map((section, index) => (
                  <motion.div key={index} initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.1 * index }} className="border-l-4 border-slate-200 pl-4">
                    <h3 className="font-semibold text-slate-900 flex items-center gap-2 mb-2">
                      {getSectionIcon(section.title)}
                      {section.title}
                    </h3>
                    <div className="text-slate-600 whitespace-pre-wrap text-sm leading-relaxed">
                      {section.content.split('\n').map((line, i) => (
                        <p key={i} className={line.startsWith('-') || line.startsWith('•') ? 'ml-4' : ''}>{line}</p>
                      ))}
                    </div>
                  </motion.div>
                ))}
                {formatAnalysis(analysis.analysis).length === 0 && (
                  <div className="prose prose-slate max-w-none">
                    <div className="whitespace-pre-wrap text-slate-600">{analysis.analysis}</div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Empty State */}
      {!analysis && !loading && (
        <Card className="border-slate-200 border-dashed">
          <CardContent className="p-12 text-center">
            <Brain className="w-16 h-16 text-slate-300 mx-auto mb-4" />
            <h3 className="font-heading text-xl font-semibold text-slate-700 mb-2">Ready to Analyze</h3>
            <p className="text-slate-500 max-w-md mx-auto">
              Select your date range and scope, then click "Analyze Teams" to get AI-powered insights 
              on your team's site visit performance, activity levels, and expense patterns.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default AIAnalysisPage;
