import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import * as api from '../services/api';
import { toast } from 'sonner';
import { 
  Plus, 
  Search, 
  Filter,
  FileText,
  Check,
  X,
  Clock,
  IndianRupee,
  Upload,
  Eye
} from 'lucide-react';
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
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../components/ui/table';
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from '../components/ui/tabs';

const statusColors = {
  Draft: 'bg-slate-100 text-slate-800 border-slate-200',
  Submitted: 'bg-amber-100 text-amber-800 border-amber-200',
  Approved: 'bg-emerald-100 text-emerald-800 border-emerald-200',
  Rejected: 'bg-red-100 text-red-800 border-red-200',
  Paid: 'bg-sky-100 text-sky-800 border-sky-200',
};

const AdvanceRequestsPage = () => {
  const { user, isRBOHead, isFinance, isLeadership } = useAuth();
  const [requests, setRequests] = useState([]);
  const [projectSites, setProjectSites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [showApproval, setShowApproval] = useState(false);
  const [showPayment, setShowPayment] = useState(false);
  const [selectedRequest, setSelectedRequest] = useState(null);
  const [activeTab, setActiveTab] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');

  const [formData, setFormData] = useState({
    date_of_travel: '',
    project_sites_planned: [],
    no_of_people: 1,
    expected_travel_time: 0,
    expected_travel_distance: 0,
    vehicle_type: 'OWN',
    budget_petrol: 0,
    budget_maintenance: 0,
    budget_hired_vehicle: 0,
    budget_pocket_expenses: 0,
    remarks: ''
  });

  useEffect(() => {
    loadData();
  }, [activeTab]);

  const loadData = async () => {
    try {
      const params = {};
      if (activeTab === 'my') params.my_requests = true;
      if (activeTab === 'pending') params.pending_approval = true;
      if (activeTab !== 'all' && activeTab !== 'my' && activeTab !== 'pending') {
        params.status = activeTab;
      }

      const [requestsRes, sitesRes] = await Promise.all([
        api.getAdvanceRequests(params),
        api.getProjectSites()
      ]);
      setRequests(requestsRes.data);
      setProjectSites(sitesRes.data);
    } catch (error) {
      console.error('Error loading data:', error);
      toast.error('Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await api.createAdvanceRequest(formData);
      toast.success('Advance request created successfully');
      setShowForm(false);
      resetForm();
      loadData();
    } catch (error) {
      console.error('Error creating request:', error);
      toast.error(error.response?.data?.detail || 'Failed to create request');
    }
  };

  const handleSubmitRequest = async (requestId) => {
    try {
      await api.submitAdvanceRequest(requestId);
      toast.success('Request submitted for approval');
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to submit request');
    }
  };

  const handleApproval = async (action, remarks) => {
    try {
      await api.approveAdvanceRequest(selectedRequest.id, { action, remarks });
      toast.success(`Request ${action}d successfully`);
      setShowApproval(false);
      setSelectedRequest(null);
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to process approval');
    }
  };

  const handlePayment = async (paymentRef) => {
    try {
      await api.payAdvanceRequest(selectedRequest.id, { payment_reference: paymentRef });
      toast.success('Payment recorded successfully');
      setShowPayment(false);
      setSelectedRequest(null);
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to record payment');
    }
  };

  const resetForm = () => {
    setFormData({
      date_of_travel: '',
      project_sites_planned: [],
      no_of_people: 1,
      expected_travel_time: 0,
      expected_travel_distance: 0,
      vehicle_type: 'OWN',
      budget_petrol: 0,
      budget_maintenance: 0,
      budget_hired_vehicle: 0,
      budget_pocket_expenses: 0,
      remarks: ''
    });
  };

  const totalBudget = formData.budget_petrol + formData.budget_maintenance + 
                       formData.budget_hired_vehicle + formData.budget_pocket_expenses;
  const advanceAmount = totalBudget * 0.75;

  const filteredRequests = requests.filter(req => 
    req.reference_no?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    req.requester_name?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="font-heading text-3xl font-bold text-slate-900 tracking-tight">
            Advance Requests
          </h1>
          <p className="text-slate-500 mt-1">Manage site visit advance requisitions (Annexure-A)</p>
        </div>
        <Button 
          onClick={() => setShowForm(true)} 
          className="bg-slate-900 hover:bg-slate-800"
          data-testid="create-advance-btn"
        >
          <Plus size={16} className="mr-2" />
          New Request
        </Button>
      </div>

      {/* Tabs & Search */}
      <div className="flex flex-col md:flex-row gap-4">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="flex-1">
          <TabsList className="bg-slate-100">
            <TabsTrigger value="all" data-testid="tab-all">All</TabsTrigger>
            <TabsTrigger value="my" data-testid="tab-my">My Requests</TabsTrigger>
            {(isRBOHead || isLeadership) && (
              <TabsTrigger value="pending" data-testid="tab-pending">Pending Approval</TabsTrigger>
            )}
            {isFinance && (
              <TabsTrigger value="Approved" data-testid="tab-approved">Ready for Payment</TabsTrigger>
            )}
          </TabsList>
        </Tabs>
        <div className="relative w-full md:w-64">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" size={16} />
          <Input 
            placeholder="Search requests..." 
            className="pl-10"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            data-testid="search-input"
          />
        </div>
      </div>

      {/* Requests Table */}
      <Card className="border-slate-200">
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow className="bg-slate-50">
                <TableHead>Reference No</TableHead>
                <TableHead>Requester</TableHead>
                <TableHead>Travel Date</TableHead>
                <TableHead>Sites</TableHead>
                <TableHead className="text-right">Total Budget</TableHead>
                <TableHead className="text-right">Advance (75%)</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={8} className="text-center py-8">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-slate-900 mx-auto"></div>
                  </TableCell>
                </TableRow>
              ) : filteredRequests.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={8} className="text-center py-8 text-slate-500">
                    No advance requests found
                  </TableCell>
                </TableRow>
              ) : (
                filteredRequests.map((request) => (
                  <TableRow key={request.id} className="hover:bg-slate-50">
                    <TableCell className="font-mono text-sm">{request.reference_no}</TableCell>
                    <TableCell>{request.requester_name}</TableCell>
                    <TableCell>{request.date_of_travel}</TableCell>
                    <TableCell>
                      <span className="text-sm text-slate-600">
                        {request.project_sites_planned?.length || 0} sites
                      </span>
                    </TableCell>
                    <TableCell className="text-right font-medium">
                      ₹{request.total_budget?.toLocaleString()}
                    </TableCell>
                    <TableCell className="text-right font-medium text-orange-600">
                      ₹{request.advance_amount?.toLocaleString()}
                    </TableCell>
                    <TableCell>
                      <Badge className={`${statusColors[request.status]} border`}>
                        {request.status}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex items-center justify-end gap-2">
                        {request.status === 'Draft' && request.requester_id === user?.user_id && (
                          <Button 
                            size="sm" 
                            variant="outline"
                            onClick={() => handleSubmitRequest(request.id)}
                            data-testid={`submit-${request.id}`}
                          >
                            Submit
                          </Button>
                        )}
                        {request.status === 'Submitted' && (isRBOHead || isLeadership) && (
                          <Button 
                            size="sm"
                            onClick={() => {
                              setSelectedRequest(request);
                              setShowApproval(true);
                            }}
                            data-testid={`approve-${request.id}`}
                          >
                            Review
                          </Button>
                        )}
                        {request.status === 'Approved' && isFinance && (
                          <Button 
                            size="sm"
                            className="bg-emerald-600 hover:bg-emerald-700"
                            onClick={() => {
                              setSelectedRequest(request);
                              setShowPayment(true);
                            }}
                            data-testid={`pay-${request.id}`}
                          >
                            <IndianRupee size={14} className="mr-1" />
                            Pay
                          </Button>
                        )}
                      </div>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Create Form Dialog */}
      <Dialog open={showForm} onOpenChange={setShowForm}>
        <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle className="font-heading text-xl">New Advance Request (Annexure-A)</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label>Date of Travel</Label>
                <Input 
                  type="date" 
                  value={formData.date_of_travel}
                  onChange={(e) => setFormData({...formData, date_of_travel: e.target.value})}
                  required
                  data-testid="input-travel-date"
                />
              </div>
              <div className="space-y-2">
                <Label>Number of People</Label>
                <Input 
                  type="number" 
                  min="1"
                  value={formData.no_of_people}
                  onChange={(e) => setFormData({...formData, no_of_people: parseInt(e.target.value)})}
                  required
                  data-testid="input-people-count"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label>Expected Travel Time (hours)</Label>
                <Input 
                  type="number" 
                  step="0.5"
                  value={formData.expected_travel_time}
                  onChange={(e) => setFormData({...formData, expected_travel_time: parseFloat(e.target.value)})}
                  data-testid="input-travel-time"
                />
              </div>
              <div className="space-y-2">
                <Label>Expected Distance (km)</Label>
                <Input 
                  type="number" 
                  value={formData.expected_travel_distance}
                  onChange={(e) => setFormData({...formData, expected_travel_distance: parseFloat(e.target.value)})}
                  data-testid="input-distance"
                />
              </div>
            </div>

            <div className="space-y-2">
              <Label>Vehicle Type</Label>
              <Select 
                value={formData.vehicle_type} 
                onValueChange={(value) => setFormData({...formData, vehicle_type: value})}
              >
                <SelectTrigger data-testid="select-vehicle-type">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="OWN">Own Vehicle</SelectItem>
                  <SelectItem value="HIRED">Hired Vehicle</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="bg-slate-50 p-4 rounded-lg space-y-4">
              <h4 className="font-medium text-slate-900">Expected Budget</h4>
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Petrol/Diesel (₹)</Label>
                  <Input 
                    type="number" 
                    value={formData.budget_petrol}
                    onChange={(e) => setFormData({...formData, budget_petrol: parseFloat(e.target.value) || 0})}
                    data-testid="input-budget-petrol"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Vehicle Maintenance (₹)</Label>
                  <Input 
                    type="number" 
                    value={formData.budget_maintenance}
                    onChange={(e) => setFormData({...formData, budget_maintenance: parseFloat(e.target.value) || 0})}
                    data-testid="input-budget-maintenance"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Hired Vehicle (₹)</Label>
                  <Input 
                    type="number" 
                    value={formData.budget_hired_vehicle}
                    onChange={(e) => setFormData({...formData, budget_hired_vehicle: parseFloat(e.target.value) || 0})}
                    data-testid="input-budget-hired"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Pocket Expenses (₹)</Label>
                  <Input 
                    type="number" 
                    value={formData.budget_pocket_expenses}
                    onChange={(e) => setFormData({...formData, budget_pocket_expenses: parseFloat(e.target.value) || 0})}
                    data-testid="input-budget-pocket"
                  />
                </div>
              </div>
              <div className="flex justify-between pt-4 border-t border-slate-200">
                <div>
                  <p className="text-sm text-slate-500">Total Budget</p>
                  <p className="text-xl font-bold text-slate-900">₹{totalBudget.toLocaleString()}</p>
                </div>
                <div className="text-right">
                  <p className="text-sm text-slate-500">Advance Amount (75%)</p>
                  <p className="text-xl font-bold text-orange-600">₹{advanceAmount.toLocaleString()}</p>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <Label>Remarks</Label>
              <Textarea 
                value={formData.remarks}
                onChange={(e) => setFormData({...formData, remarks: e.target.value})}
                placeholder="Additional notes..."
                data-testid="input-remarks"
              />
            </div>

            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setShowForm(false)}>
                Cancel
              </Button>
              <Button type="submit" className="bg-slate-900" data-testid="submit-form">
                Create Request
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Approval Dialog */}
      <Dialog open={showApproval} onOpenChange={setShowApproval}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle className="font-heading">Review Advance Request</DialogTitle>
          </DialogHeader>
          {selectedRequest && (
            <div className="space-y-4">
              <div className="bg-slate-50 p-4 rounded-lg">
                <p className="text-sm text-slate-500">Reference: {selectedRequest.reference_no}</p>
                <p className="text-lg font-medium">{selectedRequest.requester_name}</p>
                <p className="text-sm text-slate-600">Travel Date: {selectedRequest.date_of_travel}</p>
                <div className="mt-2 pt-2 border-t border-slate-200">
                  <p className="text-sm text-slate-500">Advance Amount Requested</p>
                  <p className="text-2xl font-bold text-orange-600">₹{selectedRequest.advance_amount?.toLocaleString()}</p>
                </div>
              </div>
              <div className="flex gap-3">
                <Button 
                  className="flex-1 bg-emerald-600 hover:bg-emerald-700"
                  onClick={() => handleApproval('approve', '')}
                  data-testid="confirm-approve"
                >
                  <Check size={16} className="mr-2" />
                  Approve
                </Button>
                <Button 
                  variant="destructive"
                  className="flex-1"
                  onClick={() => handleApproval('reject', '')}
                  data-testid="confirm-reject"
                >
                  <X size={16} className="mr-2" />
                  Reject
                </Button>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>

      {/* Payment Dialog */}
      <Dialog open={showPayment} onOpenChange={setShowPayment}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle className="font-heading">Record Payment</DialogTitle>
          </DialogHeader>
          {selectedRequest && (
            <form onSubmit={(e) => {
              e.preventDefault();
              const formData = new FormData(e.target);
              handlePayment(formData.get('payment_ref'));
            }} className="space-y-4">
              <div className="bg-emerald-50 p-4 rounded-lg">
                <p className="text-sm text-emerald-600">Amount to Pay</p>
                <p className="text-3xl font-bold text-emerald-700">₹{selectedRequest.advance_amount?.toLocaleString()}</p>
              </div>
              <div className="space-y-2">
                <Label>Payment Reference Number</Label>
                <Input name="payment_ref" required placeholder="Enter transaction/reference number" data-testid="input-payment-ref" />
              </div>
              <DialogFooter>
                <Button type="button" variant="outline" onClick={() => setShowPayment(false)}>
                  Cancel
                </Button>
                <Button type="submit" className="bg-emerald-600 hover:bg-emerald-700" data-testid="confirm-payment">
                  Confirm Payment
                </Button>
              </DialogFooter>
            </form>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default AdvanceRequestsPage;
