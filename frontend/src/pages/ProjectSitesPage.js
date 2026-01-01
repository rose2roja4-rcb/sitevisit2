import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import * as api from '../services/api';
import { toast } from 'sonner';
import { Plus, MapPin, Search } from 'lucide-react';
import { Card, CardContent } from '../components/ui/card';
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

const ProjectSitesPage = () => {
  const { isAdmin } = useAuth();
  const [sites, setSites] = useState([]);
  const [federations, setFederations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [formData, setFormData] = useState({ name: '', location: '', federation_id: '', description: '' });

  useEffect(() => { loadData(); }, []);

  const loadData = async () => {
    try {
      const [sitesRes, fedRes] = await Promise.all([
        api.getProjectSites(),
        api.getFederations()
      ]);
      setSites(sitesRes.data);
      setFederations(fedRes.data);
    } catch (error) {
      toast.error('Failed to load project sites');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await api.createProjectSite(formData);
      toast.success('Project site created successfully');
      setShowForm(false);
      setFormData({ name: '', location: '', federation_id: '', description: '' });
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create project site');
    }
  };

  const getFederationName = (id) => federations.find(f => f.id === id)?.name || '-';

  const filteredSites = sites.filter(site =>
    site.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    site.location?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="font-heading text-3xl font-bold text-slate-900 tracking-tight">Project Sites</h1>
          <p className="text-slate-500 mt-1">Manage real estate project sites for site visits</p>
        </div>
        {isAdmin && (
          <Button onClick={() => setShowForm(true)} className="bg-slate-900 hover:bg-slate-800" data-testid="create-site-btn">
            <Plus size={16} className="mr-2" />
            Add Project Site
          </Button>
        )}
      </div>

      <div className="relative w-full md:w-64">
        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" size={16} />
        <Input placeholder="Search sites..." className="pl-10" value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} data-testid="search-sites" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {loading ? (
          <div className="col-span-full flex justify-center py-12"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-slate-900"></div></div>
        ) : filteredSites.length === 0 ? (
          <div className="col-span-full text-center py-12 text-slate-500">No project sites found</div>
        ) : (
          filteredSites.map((site) => (
            <Card key={site.id} className="border-slate-200 hover:shadow-md transition-shadow">
              <CardContent className="p-6">
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-emerald-100 rounded-lg flex items-center justify-center">
                      <MapPin className="w-5 h-5 text-emerald-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-slate-900">{site.name}</h3>
                      <p className="text-sm text-slate-500">{site.location}</p>
                    </div>
                  </div>
                  <Badge className="bg-emerald-100 text-emerald-800 border-emerald-200">{site.status || 'Active'}</Badge>
                </div>
                <div className="mt-4 pt-4 border-t border-slate-100">
                  <p className="text-xs text-slate-500 uppercase tracking-wider">Federation</p>
                  <p className="text-sm font-medium text-slate-700">{getFederationName(site.federation_id)}</p>
                </div>
                {site.description && <p className="text-sm text-slate-600 mt-3">{site.description}</p>}
              </CardContent>
            </Card>
          ))
        )}
      </div>

      <Dialog open={showForm} onOpenChange={setShowForm}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle className="font-heading flex items-center gap-2">
              <MapPin size={20} />
              Add Project Site
            </DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label>Site Name *</Label>
              <Input value={formData.name} onChange={(e) => setFormData({...formData, name: e.target.value})} required placeholder="e.g., Green Valley Phase 2" data-testid="input-name" />
            </div>
            <div className="space-y-2">
              <Label>Location *</Label>
              <Input value={formData.location} onChange={(e) => setFormData({...formData, location: e.target.value})} required placeholder="e.g., Bangalore, Karnataka" data-testid="input-location" />
            </div>
            <div className="space-y-2">
              <Label>Federation *</Label>
              <Select value={formData.federation_id} onValueChange={(v) => setFormData({...formData, federation_id: v})}>
                <SelectTrigger data-testid="select-federation"><SelectValue placeholder="Select federation" /></SelectTrigger>
                <SelectContent>
                  {federations.map(fed => <SelectItem key={fed.id} value={fed.id}>{fed.name}</SelectItem>)}
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label>Description</Label>
              <Textarea value={formData.description} onChange={(e) => setFormData({...formData, description: e.target.value})} placeholder="Site details..." data-testid="input-description" />
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setShowForm(false)}>Cancel</Button>
              <Button type="submit" className="bg-slate-900" data-testid="submit-site">Create Site</Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default ProjectSitesPage;
