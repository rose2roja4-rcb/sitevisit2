import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import * as api from '../services/api';
import { toast } from 'sonner';
import { Plus, Building2, Edit, ChevronRight } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import { Badge } from '../components/ui/badge';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from '../components/ui/dialog';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from '../components/ui/tabs';

const FederationsPage = () => {
  const { isAdmin } = useAuth();
  const [federations, setFederations] = useState([]);
  const [rbos, setRBOs] = useState([]);
  const [rbus, setRBUs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('federations');
  const [showForm, setShowForm] = useState(false);
  const [formType, setFormType] = useState('federation');
  const [formData, setFormData] = useState({ name: '', description: '', federation_id: '', rbo_id: '' });

  useEffect(() => { loadData(); }, []);

  const loadData = async () => {
    try {
      const [fedRes, rboRes, rbuRes] = await Promise.all([
        api.getFederations(),
        api.getRBOs(),
        api.getRBUs()
      ]);
      setFederations(fedRes.data);
      setRBOs(rboRes.data);
      setRBUs(rbuRes.data);
    } catch (error) {
      toast.error('Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (formType === 'federation') {
        await api.createFederation({ name: formData.name, description: formData.description });
      } else if (formType === 'rbo') {
        await api.createRBO({ name: formData.name, description: formData.description, federation_id: formData.federation_id });
      } else {
        await api.createRBU({ name: formData.name, description: formData.description, rbo_id: formData.rbo_id });
      }
      toast.success(`${formType.toUpperCase()} created successfully`);
      setShowForm(false);
      setFormData({ name: '', description: '', federation_id: '', rbo_id: '' });
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create');
    }
  };

  const openForm = (type) => {
    setFormType(type);
    setFormData({ name: '', description: '', federation_id: '', rbo_id: '' });
    setShowForm(true);
  };

  const getFederationName = (id) => federations.find(f => f.id === id)?.name || '-';
  const getRBOName = (id) => rbos.find(r => r.id === id)?.name || '-';

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="font-heading text-3xl font-bold text-slate-900 tracking-tight">Organization Structure</h1>
          <p className="text-slate-500 mt-1">Manage Federations, RBOs, and RBUs</p>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <TabsList className="bg-slate-100">
            <TabsTrigger value="federations" data-testid="tab-federations">Federations</TabsTrigger>
            <TabsTrigger value="rbos" data-testid="tab-rbos">RBOs</TabsTrigger>
            <TabsTrigger value="rbus" data-testid="tab-rbus">RBUs</TabsTrigger>
          </TabsList>
          {isAdmin && (
            <Button onClick={() => openForm(activeTab === 'federations' ? 'federation' : activeTab === 'rbos' ? 'rbo' : 'rbu')} className="bg-slate-900 hover:bg-slate-800" data-testid="create-btn">
              <Plus size={16} className="mr-2" />
              Add {activeTab === 'federations' ? 'Federation' : activeTab === 'rbos' ? 'RBO' : 'RBU'}
            </Button>
          )}
        </div>

        <TabsContent value="federations" className="mt-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {loading ? (
              <div className="col-span-full flex justify-center py-12"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-slate-900"></div></div>
            ) : federations.length === 0 ? (
              <div className="col-span-full text-center py-12 text-slate-500">No federations found</div>
            ) : (
              federations.map((fed) => (
                <Card key={fed.id} className="border-slate-200 hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center">
                          <Building2 className="w-5 h-5 text-orange-600" />
                        </div>
                        <div>
                          <h3 className="font-semibold text-slate-900">{fed.name}</h3>
                          <p className="text-sm text-slate-500">{rbos.filter(r => r.federation_id === fed.id).length} RBOs</p>
                        </div>
                      </div>
                      <Badge className="bg-emerald-100 text-emerald-800 border-emerald-200">{fed.status || 'Active'}</Badge>
                    </div>
                    {fed.description && <p className="text-sm text-slate-600 mt-3">{fed.description}</p>}
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </TabsContent>

        <TabsContent value="rbos" className="mt-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {rbos.length === 0 ? (
              <div className="col-span-full text-center py-12 text-slate-500">No RBOs found</div>
            ) : (
              rbos.map((rbo) => (
                <Card key={rbo.id} className="border-slate-200 hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div>
                        <h3 className="font-semibold text-slate-900">{rbo.name}</h3>
                        <p className="text-sm text-slate-500 flex items-center gap-1 mt-1">
                          <Building2 size={12} />
                          {getFederationName(rbo.federation_id)}
                        </p>
                      </div>
                      <Badge className="bg-sky-100 text-sky-800 border-sky-200">{rbus.filter(u => u.rbo_id === rbo.id).length} RBUs</Badge>
                    </div>
                    {rbo.description && <p className="text-sm text-slate-600 mt-3">{rbo.description}</p>}
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </TabsContent>

        <TabsContent value="rbus" className="mt-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {rbus.length === 0 ? (
              <div className="col-span-full text-center py-12 text-slate-500">No RBUs found</div>
            ) : (
              rbus.map((rbu) => (
                <Card key={rbu.id} className="border-slate-200 hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <h3 className="font-semibold text-slate-900">{rbu.name}</h3>
                    <p className="text-sm text-slate-500 mt-1">{getRBOName(rbu.rbo_id)}</p>
                    {rbu.description && <p className="text-sm text-slate-600 mt-2">{rbu.description}</p>}
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </TabsContent>
      </Tabs>

      <Dialog open={showForm} onOpenChange={setShowForm}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle className="font-heading">Add {formType === 'federation' ? 'Federation' : formType === 'rbo' ? 'RBO' : 'RBU'}</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label>Name *</Label>
              <Input value={formData.name} onChange={(e) => setFormData({...formData, name: e.target.value})} required data-testid="input-name" />
            </div>
            {formType === 'rbo' && (
              <div className="space-y-2">
                <Label>Federation *</Label>
                <Select value={formData.federation_id} onValueChange={(v) => setFormData({...formData, federation_id: v})}>
                  <SelectTrigger data-testid="select-federation"><SelectValue placeholder="Select federation" /></SelectTrigger>
                  <SelectContent>
                    {federations.map(fed => <SelectItem key={fed.id} value={fed.id}>{fed.name}</SelectItem>)}
                  </SelectContent>
                </Select>
              </div>
            )}
            {formType === 'rbu' && (
              <div className="space-y-2">
                <Label>RBO *</Label>
                <Select value={formData.rbo_id} onValueChange={(v) => setFormData({...formData, rbo_id: v})}>
                  <SelectTrigger data-testid="select-rbo"><SelectValue placeholder="Select RBO" /></SelectTrigger>
                  <SelectContent>
                    {rbos.map(rbo => <SelectItem key={rbo.id} value={rbo.id}>{rbo.name}</SelectItem>)}
                  </SelectContent>
                </Select>
              </div>
            )}
            <div className="space-y-2">
              <Label>Description</Label>
              <Textarea value={formData.description} onChange={(e) => setFormData({...formData, description: e.target.value})} data-testid="input-description" />
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setShowForm(false)}>Cancel</Button>
              <Button type="submit" className="bg-slate-900" data-testid="submit-form">Create</Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default FederationsPage;
