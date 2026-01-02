import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import * as api from '../services/api';
import { toast } from 'sonner';
import { 
  Plus, 
  Search,
  Receipt,
  Check,
  X,
  IndianRupee,
  Camera,
  MapPin,
  Users,
  Route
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
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '../components/ui/accordion';

const statusColors = {
  Draft: 'bg-slate-100 text-slate-800 border-slate-200',
  Submitted: 'bg-amber-100 text-amber-800 border-amber-200',
  Verified: 'bg-purple-100 text-purple-800 border-purple-200',
  Approved: 'bg-emerald-100 text-emerald-800 border-emerald-200',
  Rejected: 'bg-red-100 text-red-800 border-red-200',
  Paid: 'bg-sky-100 text-sky-800 border-sky-200',
};

const FinalClaimsPage = () => {
  const { user, isSiteMgmtHead, isFinance, isProjectSiteManager } = useAuth();
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [showApproval, setShowApproval] = useState(false);
  const [showPayment, setShowPayment] = useState(false);
  const [selectedClaim, setSelectedClaim] = useState(null);
  const [activeTab, setActiveTab] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');

  const [formData, setFormData] = useState({
    linked_advance_id: '',
    no_of_people_travelled: 1,
    actual_travel_time: 0,
    actual_travel_distance: 0,
    vehicle_type: 'OWN',
    vehicle_number: '',
    vehicle_make: '',
    expense_petrol: 0,
    expense_maintenance: 0,
    expense_hired_vehicle: 0,
    expense_pocket: 0,
    travel_persons: [],
    project_visits: [],
    travel_legs: [],
    remarks: ''
  });

  useEffect(() => {
    loadData();
  }, [activeTab]);

  const loadData = async () => {
    try {
      const params = {};
      if (activeTab === 'my') params.my_claims = true;
      if (activeTab === 'verify') params.pending_verification = true;
      if (activeTab === 'approve') params.pending_approval = true;
      if (activeTab === 'pay') params.pending_payment = true;

      const response = await api.getFinalClaims(params);
      setClaims(response.data);
    } catch (error) {
      console.error('Error loading claims:', error);
      toast.error('Failed to load claims');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await api.createFinalClaim(formData);
      toast.success('Final claim created successfully');
      setShowForm(false);
      resetForm();
      loadData();
    } catch (error) {
      console.error('Error creating claim:', error);
      toast.error(error.response?.data?.detail || 'Failed to create claim');
    }
  };

  const handleSubmitClaim = async (claimId) => {
    try {
      await api.submitFinalClaim(claimId);
      toast.success('Claim submitted for verification');
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to submit claim');
    }
  };

  const handleVerify = async (action, remarks) => {
    try {
      await api.verifyFinalClaim(selectedClaim.id, { action, remarks });
      toast.success(`Claim ${action}d successfully`);
      setShowApproval(false);
      setSelectedClaim(null);
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to verify claim');
    }
  };

  const handleApprove = async (action, remarks) => {
    try {
      await api.approveFinalClaim(selectedClaim.id, { action, remarks });
      toast.success(`Claim ${action}d successfully`);
      setShowApproval(false);
      setSelectedClaim(null);
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to approve claim');
    }
  };

  const handlePayment = async (paymentRef) => {
    try {
      await api.payFinalClaim(selectedClaim.id, { payment_reference: paymentRef });
      toast.success('Payment recorded successfully');
      setShowPayment(false);
      setSelectedClaim(null);
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to record payment');
    }
  };

  const resetForm = () => {
    setFormData({
      linked_advance_id: '',
      no_of_people_travelled: 1,
      actual_travel_time: 0,
      actual_travel_distance: 0,
      vehicle_type: 'OWN',
      vehicle_number: '',
      vehicle_make: '',
      expense_petrol: 0,
      expense_maintenance: 0,
      expense_hired_vehicle: 0,
      expense_pocket: 0,
      travel_persons: [],
      project_visits: [],
      travel_legs: [],
      remarks: ''
    });
  };

  const totalExpenses = formData.expense_petrol + formData.expense_maintenance + 
                         formData.expense_hired_vehicle + formData.expense_pocket;

  const filteredClaims = claims.filter(claim => 
    claim.reference_no?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    claim.claimant_name?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const addTravelPerson = () => {
    setFormData({
      ...formData,
      travel_persons: [...formData.travel_persons, { name: '', category: 'Wealth Advisor', aadhar_no: '' }]
    });
  };

  const updateTravelPerson = (index, field, value) => {
    const updated = [...formData.travel_persons];
    updated[index][field] = value;
    setFormData({ ...formData, travel_persons: updated });
  };

  const addTravelLeg = () => {
    setFormData({
      ...formData,
      travel_legs: [...formData.travel_legs, { 
        start_place: '', start_time: '', end_time: '', 
        next_place: '', reason: '', distance_km: 0 
      }]
    });
  };

  const updateTravelLeg = (index, field, value) => {
    const updated = [...formData.travel_legs];
    updated[index][field] = value;
    setFormData({ ...formData, travel_legs: updated });
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="font-heading text-3xl font-bold text-slate-900 tracking-tight">
            Final Claims
          </h1>
          <p className="text-slate-500 mt-1">Manage site visit expense claims (Annexure-B)</p>
        </div>
        <Button 
          onClick={() => setShowForm(true)} 
          className="bg-slate-900 hover:bg-slate-800"
          data-testid="create-claim-btn"
        >
          <Plus size={16} className="mr-2" />
          New Claim
        </Button>
      </div>

      {/* Tabs & Search */}
      <div className="flex flex-col md:flex-row gap-4">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="flex-1">
          <TabsList className="bg-slate-100">
            <TabsTrigger value="all" data-testid="tab-all">All</TabsTrigger>
            <TabsTrigger value="my" data-testid="tab-my">My Claims</TabsTrigger>
            {isSiteMgmtHead && (
              <>
                <TabsTrigger value="verify" data-testid="tab-verify">Pending Verification</TabsTrigger>
                <TabsTrigger value="approve" data-testid="tab-approve">Pending Approval</TabsTrigger>
              </>
            )}
            {isFinance && (
              <TabsTrigger value="pay" data-testid="tab-pay">Ready for Payment</TabsTrigger>
            )}
          </TabsList>
        </Tabs>
        <div className="relative w-full md:w-64">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" size={16} />
          <Input 
            placeholder="Search claims..." 
            className="pl-10"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            data-testid="search-input"
          />
        </div>
      </div>

      {/* Claims Table */}
      <Card className="border-slate-200">
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow className="bg-slate-50">
                <TableHead>Reference No</TableHead>
                <TableHead>Claimant</TableHead>
                <TableHead>People</TableHead>
                <TableHead>Distance</TableHead>
                <TableHead className="text-right">Total Claim</TableHead>
                <TableHead className="text-right">Net Amount</TableHead>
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
              ) : filteredClaims.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={8} className="text-center py-8 text-slate-500">
                    No final claims found
                  </TableCell>
                </TableRow>
              ) : (
                filteredClaims.map((claim) => (
                  <TableRow key={claim.id} className="hover:bg-slate-50">
                    <TableCell className="font-mono text-sm">{claim.reference_no}</TableCell>
                    <TableCell>{claim.claimant_name}</TableCell>
                    <TableCell>{claim.no_of_people_travelled}</TableCell>
                    <TableCell>{claim.actual_travel_distance} km</TableCell>
                    <TableCell className="text-right font-medium">
                      ₹{claim.total_claim_amount?.toLocaleString()}
                    </TableCell>
                    <TableCell className="text-right font-medium text-emerald-600">
                      ₹{claim.net_claim_amount?.toLocaleString()}
                    </TableCell>
                    <TableCell>
                      <Badge className={`${statusColors[claim.status]} border`}>
                        {claim.status}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex items-center justify-end gap-2">
                        {claim.status === 'Draft' && claim.claimant_id === user?.user_id && (
                          <Button 
                            size="sm" 
                            variant="outline"
                            onClick={() => handleSubmitClaim(claim.id)}
                            data-testid={`submit-${claim.id}`}
                          >
                            Submit
                          </Button>
                        )}
                        {claim.status === 'Submitted' && isSiteMgmtHead && (
                          <Button 
                            size="sm"
                            onClick={() => {
                              setSelectedClaim(claim);
                              setShowApproval(true);
                            }}
                            data-testid={`verify-${claim.id}`}
                          >
                            Verify
                          </Button>
                        )}
                        {claim.status === 'Verified' && isSiteMgmtHead && (
                          <Button 
                            size="sm"
                            className="bg-emerald-600 hover:bg-emerald-700"
                            onClick={() => {
                              setSelectedClaim(claim);
                              setShowApproval(true);
                            }}
                            data-testid={`approve-${claim.id}`}
                          >
                            Approve
                          </Button>
                        )}
                        {claim.status === 'Approved' && isFinance && (
                          <Button 
                            size="sm"
                            className="bg-emerald-600 hover:bg-emerald-700"
                            onClick={() => {
                              setSelectedClaim(claim);
                              setShowPayment(true);
                            }}
                            data-testid={`pay-${claim.id}`}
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
        <DialogContent className="max-w-3xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle className="font-heading text-xl">New Final Claim (Annexure-B)</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Basic Info */}
            <div className="grid grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label>People Travelled</Label>
                <Input 
                  type="number" 
                  min="1"
                  value={formData.no_of_people_travelled}
                  onChange={(e) => setFormData({...formData, no_of_people_travelled: parseInt(e.target.value)})}
                  required
                  data-testid="input-people"
                />
              </div>
              <div className="space-y-2">
                <Label>Travel Time (hours)</Label>
                <Input 
                  type="number" 
                  step="0.5"
                  value={formData.actual_travel_time}
                  onChange={(e) => setFormData({...formData, actual_travel_time: parseFloat(e.target.value)})}
                  data-testid="input-time"
                />
              </div>
              <div className="space-y-2">
                <Label>Distance (km)</Label>
                <Input 
                  type="number" 
                  value={formData.actual_travel_distance}
                  onChange={(e) => setFormData({...formData, actual_travel_distance: parseFloat(e.target.value)})}
                  data-testid="input-distance"
                />
              </div>
            </div>

            {/* Vehicle Details */}
            <div className="grid grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label>Vehicle Type</Label>
                <Select 
                  value={formData.vehicle_type} 
                  onValueChange={(value) => setFormData({...formData, vehicle_type: value})}
                >
                  <SelectTrigger data-testid="select-vehicle">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="OWN">Own Vehicle</SelectItem>
                    <SelectItem value="HIRED">Hired Vehicle</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label>Vehicle Number</Label>
                <Input 
                  value={formData.vehicle_number}
                  onChange={(e) => setFormData({...formData, vehicle_number: e.target.value})}
                  placeholder="e.g., KA 01 AB 1234"
                  data-testid="input-vehicle-no"
                />
              </div>
              <div className="space-y-2">
                <Label>Vehicle Make/Type</Label>
                <Input 
                  value={formData.vehicle_make}
                  onChange={(e) => setFormData({...formData, vehicle_make: e.target.value})}
                  placeholder="e.g., Honda City"
                  data-testid="input-vehicle-make"
                />
              </div>
            </div>

            {/* Expenses */}
            <div className="bg-slate-50 p-4 rounded-lg space-y-4">
              <h4 className="font-medium text-slate-900 flex items-center gap-2">
                <IndianRupee size={18} />
                Actual Expenses
              </h4>
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Petrol/Diesel (₹)</Label>
                  <Input 
                    type="number" 
                    value={formData.expense_petrol}
                    onChange={(e) => setFormData({...formData, expense_petrol: parseFloat(e.target.value) || 0})}
                    data-testid="input-expense-petrol"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Vehicle Maintenance (₹)</Label>
                  <Input 
                    type="number" 
                    value={formData.expense_maintenance}
                    onChange={(e) => setFormData({...formData, expense_maintenance: parseFloat(e.target.value) || 0})}
                    data-testid="input-expense-maintenance"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Hired Vehicle (₹)</Label>
                  <Input 
                    type="number" 
                    value={formData.expense_hired_vehicle}
                    onChange={(e) => setFormData({...formData, expense_hired_vehicle: parseFloat(e.target.value) || 0})}
                    data-testid="input-expense-hired"
                  />
                </div>
                <div className="space-y-2">
                  <Label>Pocket Expenses (₹)</Label>
                  <Input 
                    type="number" 
                    value={formData.expense_pocket}
                    onChange={(e) => setFormData({...formData, expense_pocket: parseFloat(e.target.value) || 0})}
                    data-testid="input-expense-pocket"
                  />
                </div>
              </div>
              <div className="pt-4 border-t border-slate-200">
                <div className="flex justify-between items-center">
                  <span className="text-slate-600">Total Claim Amount</span>
                  <span className="text-2xl font-bold text-slate-900">₹{totalExpenses.toLocaleString()}</span>
                </div>
              </div>
            </div>

            {/* Accordion Sections */}
            <Accordion type="multiple" className="space-y-2">
              {/* Travel Persons */}
              <AccordionItem value="persons" className="border rounded-lg">
                <AccordionTrigger className="px-4 hover:no-underline">
                  <div className="flex items-center gap-2">
                    <Users size={18} className="text-slate-500" />
                    <span>Part A: People Travelled ({formData.travel_persons.length})</span>
                  </div>
                </AccordionTrigger>
                <AccordionContent className="px-4 pb-4">
                  <div className="space-y-3">
                    {formData.travel_persons.map((person, index) => (
                      <div key={index} className="grid grid-cols-3 gap-2 p-3 bg-slate-50 rounded">
                        <Input 
                          placeholder="Name"
                          value={person.name}
                          onChange={(e) => updateTravelPerson(index, 'name', e.target.value)}
                        />
                        <Select 
                          value={person.category} 
                          onValueChange={(v) => updateTravelPerson(index, 'category', v)}
                        >
                          <SelectTrigger>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="Manager">Manager</SelectItem>
                            <SelectItem value="Wealth Advisor">Wealth Advisor</SelectItem>
                            <SelectItem value="Buyer">Buyer</SelectItem>
                          </SelectContent>
                        </Select>
                        <Input 
                          placeholder="Aadhar (if Buyer)"
                          value={person.aadhar_no}
                          onChange={(e) => updateTravelPerson(index, 'aadhar_no', e.target.value)}
                        />
                      </div>
                    ))}
                    <Button type="button" variant="outline" size="sm" onClick={addTravelPerson}>
                      <Plus size={14} className="mr-1" /> Add Person
                    </Button>
                  </div>
                </AccordionContent>
              </AccordionItem>

              {/* Travel Legs */}
              <AccordionItem value="legs" className="border rounded-lg">
                <AccordionTrigger className="px-4 hover:no-underline">
                  <div className="flex items-center gap-2">
                    <Route size={18} className="text-slate-500" />
                    <span>Part C: Distance Details ({formData.travel_legs.length})</span>
                  </div>
                </AccordionTrigger>
                <AccordionContent className="px-4 pb-4">
                  <div className="space-y-3">
                    {formData.travel_legs.map((leg, index) => (
                      <div key={index} className="p-3 bg-slate-50 rounded space-y-2">
                        <div className="grid grid-cols-2 gap-2">
                          <Input 
                            placeholder="Start Place"
                            value={leg.start_place}
                            onChange={(e) => updateTravelLeg(index, 'start_place', e.target.value)}
                          />
                          <Input 
                            placeholder="Next Place"
                            value={leg.next_place}
                            onChange={(e) => updateTravelLeg(index, 'next_place', e.target.value)}
                          />
                        </div>
                        <div className="grid grid-cols-3 gap-2">
                          <Input 
                            type="time"
                            placeholder="Start Time"
                            value={leg.start_time}
                            onChange={(e) => updateTravelLeg(index, 'start_time', e.target.value)}
                          />
                          <Input 
                            type="time"
                            placeholder="End Time"
                            value={leg.end_time}
                            onChange={(e) => updateTravelLeg(index, 'end_time', e.target.value)}
                          />
                          <Input 
                            type="number"
                            placeholder="Distance (km)"
                            value={leg.distance_km}
                            onChange={(e) => updateTravelLeg(index, 'distance_km', parseFloat(e.target.value))}
                          />
                        </div>
                        <Input 
                          placeholder="Reason for stop"
                          value={leg.reason}
                          onChange={(e) => updateTravelLeg(index, 'reason', e.target.value)}
                        />
                      </div>
                    ))}
                    <Button type="button" variant="outline" size="sm" onClick={addTravelLeg}>
                      <Plus size={14} className="mr-1" /> Add Leg
                    </Button>
                  </div>
                </AccordionContent>
              </AccordionItem>
            </Accordion>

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
                Create Claim
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Approval Dialog */}
      <Dialog open={showApproval} onOpenChange={setShowApproval}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle className="font-heading">
              {selectedClaim?.status === 'Submitted' ? 'Verify Claim' : 'Approve Claim'}
            </DialogTitle>
          </DialogHeader>
          {selectedClaim && (
            <div className="space-y-4">
              <div className="bg-slate-50 p-4 rounded-lg">
                <p className="text-sm text-slate-500">Reference: {selectedClaim.reference_no}</p>
                <p className="text-lg font-medium">{selectedClaim.claimant_name}</p>
                <div className="grid grid-cols-2 gap-4 mt-3">
                  <div>
                    <p className="text-sm text-slate-500">Total Claim</p>
                    <p className="font-semibold">₹{selectedClaim.total_claim_amount?.toLocaleString()}</p>
                  </div>
                  <div>
                    <p className="text-sm text-slate-500">Net Amount</p>
                    <p className="font-semibold text-emerald-600">₹{selectedClaim.net_claim_amount?.toLocaleString()}</p>
                  </div>
                </div>
              </div>
              <div className="flex gap-3">
                <Button 
                  className="flex-1 bg-emerald-600 hover:bg-emerald-700"
                  onClick={() => selectedClaim.status === 'Submitted' 
                    ? handleVerify('approve', '') 
                    : handleApprove('approve', '')}
                  data-testid="confirm-approve"
                >
                  <Check size={16} className="mr-2" />
                  {selectedClaim.status === 'Submitted' ? 'Verify' : 'Approve'}
                </Button>
                <Button 
                  variant="destructive"
                  className="flex-1"
                  onClick={() => selectedClaim.status === 'Submitted' 
                    ? handleVerify('reject', '') 
                    : handleApprove('reject', '')}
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
          {selectedClaim && (
            <form onSubmit={(e) => {
              e.preventDefault();
              const formData = new FormData(e.target);
              handlePayment(formData.get('payment_ref'));
            }} className="space-y-4">
              <div className="bg-emerald-50 p-4 rounded-lg">
                <p className="text-sm text-emerald-600">Net Claim Amount</p>
                <p className="text-3xl font-bold text-emerald-700">₹{selectedClaim.net_claim_amount?.toLocaleString()}</p>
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

export default FinalClaimsPage;
