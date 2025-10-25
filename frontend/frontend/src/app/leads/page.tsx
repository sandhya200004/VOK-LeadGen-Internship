'use client';

import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/stores/auth-store';
import { leadsAPI, Lead } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Plus, Search, Edit, Trash2, Mail, ExternalLink, Download, Phone } from 'lucide-react';
import { toast } from 'sonner';
import { AppLayout } from '@/components/layout/app-layout';

export default function LeadsPage() {
  const router = useRouter();
  const { user } = useAuthStore();
  const queryClient = useQueryClient();
  const [searchQuery, setSearchQuery] = useState('');
  const [sourceFilter, setSourceFilter] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [emailFilter, setEmailFilter] = useState<string>('all');
  const [confidenceFilter, setConfidenceFilter] = useState<string>('all');
  const [cityFilter, setCityFilter] = useState<string>('');
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [editingLead, setEditingLead] = useState<Lead | null>(null);
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);

  // CSV Export Function
  const exportToCSV = () => {
    if (!leadsData?.items || leadsData.items.length === 0) {
      toast.error('No leads to export');
      return;
    }

    const headers = [
      'Company Name',
      'Contact Name',
      'Contact Title',
      'Phone',
      'Email',
      'Website',
      'LinkedIn',
      'City',
      'Area',
      'Source',
      'Status',
      'Tags',
      'Notes',
      'Created At'
    ];

    const csvRows = [
      headers.join(','),
      ...leadsData.items.map(lead => [
        `"${lead.company_name || ''}"`,
        `"${lead.contact_name || ''}"`,
        `"${lead.contact_title || ''}"`,
        `"${lead.phone_public || ''}"`,
        `"${lead.email_found || ''}"`,
        `"${lead.website || ''}"`,
        `"${lead.linkedin_url || ''}"`,
        `"${lead.location_city || ''}"`,
        `"${lead.location_area || ''}"`,
        `"${lead.source || ''}"`,
        `"${lead.outreach_status || ''}"`,
        `"${lead.tags?.join('; ') || ''}"`,
        `"${lead.notes || ''}"`,
        `"${new Date(lead.created_at).toLocaleString()}"`
      ].join(','))
    ];

    const csvContent = csvRows.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', `leads_export_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    toast.success(`Exported ${leadsData.items.length} leads to CSV`);
  };

  // Check authentication
  useEffect(() => {
    if (!user) {
      router.push('/login');
    }
  }, [user, router]);

  if (!user) {
    return null;
  }

  // Fetch leads
  const { data: leadsData, isLoading } = useQuery({
    queryKey: ['leads', searchQuery, sourceFilter, statusFilter, emailFilter, confidenceFilter, cityFilter],
    queryFn: async () => {
      const params: any = { limit: 100, skip: 0 };
      if (searchQuery) params.search = searchQuery;
      if (sourceFilter !== 'all') params.source = sourceFilter;
      if (statusFilter !== 'all') params.status = statusFilter;
      if (cityFilter) params.city = cityFilter;
      
      // Email filter
      if (emailFilter === 'with-email') params.has_email = true;
      if (emailFilter === 'without-email') params.has_email = false;
      
      // Confidence filter (requires has_email to be true)
      if (confidenceFilter !== 'all' && emailFilter !== 'without-email') {
        params.confidence = confidenceFilter;
      }
      
      return leadsAPI.getLeads(params);
    },
  });

  // Create lead mutation
  const createMutation = useMutation({
    mutationFn: leadsAPI.createLead,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] });
      setIsCreateDialogOpen(false);
      toast.success('Lead created successfully!');
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create lead');
    },
  });

  // Update lead mutation
  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<Lead> }) =>
      leadsAPI.updateLead(String(id), data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] });
      setEditingLead(null);
      toast.success('Lead updated successfully!');
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to update lead');
    },
  });

  // Delete lead mutation
  const deleteMutation = useMutation({
    mutationFn: leadsAPI.deleteLead,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] });
      toast.success('Lead deleted successfully!');
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to delete lead');
    },
  });

  const handleCreateLead = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const data = {
      company_name: formData.get('company_name') as string,
      website: formData.get('website') as string || undefined,
      linkedin_url: formData.get('linkedin_url') as string || undefined,
      contact_name: formData.get('contact_name') as string || undefined,
      contact_title: formData.get('contact_title') as string || undefined,
      location_city: formData.get('location_city') as string || undefined,
      phone_public: formData.get('phone_public') as string || undefined,
      email_found: formData.get('email_found') as string || undefined,
      source: (formData.get('source') as any) || 'Manual',
      outreach_status: (formData.get('outreach_status') as any) || 'Not contacted',
    };
    createMutation.mutate(data as unknown as Partial<Lead>);
  };

  const handleUpdateLead = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!editingLead) return;
    
    const formData = new FormData(e.currentTarget);
    const data = {
      company_name: formData.get('company_name') as string,
      website: formData.get('website') as string || undefined,
      contact_name: formData.get('contact_name') as string || undefined,
      contact_title: formData.get('contact_title') as string || undefined,
      email_found: formData.get('email_found') as string || undefined,
      outreach_status: formData.get('outreach_status') as any,
    };
    updateMutation.mutate({ id: Number(editingLead.id), data: data as unknown as Partial<Lead> });
  };

  const getStatusBadge = (status: string) => {
    const variants: Record<string, 'default' | 'secondary' | 'destructive' | 'outline'> = {
      'Not contacted': 'outline',
      'Contacted': 'secondary',
      'Responded': 'default',
      'Converted': 'default',
      'Unqualified': 'destructive',
    };
    return <Badge variant={variants[status] || 'outline'}>{status}</Badge>;
  };

  const getSourceBadge = (source: string) => {
    const colors: Record<string, string> = {
      'LinkedIn': 'bg-blue-100 text-blue-800',
      'Google Maps': 'bg-green-100 text-green-800',
      'Instagram': 'bg-pink-100 text-pink-800',
      'Manual': 'bg-gray-100 text-gray-800',
    };
    return (
      <Badge className={colors[source] || 'bg-gray-100 text-gray-800'}>
        {source}
      </Badge>
    );
  };

  return (
    <AppLayout activeRoute="/leads">
      <div className="space-y-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Leads Management</h1>
          <p className="text-gray-600 mt-2">Manage your lead database and track outreach progress</p>
        </div>

        {/* Filters and Actions */}
        <Card className="mb-6">
          <CardContent className="pt-6">
            <div className="space-y-4">
              {/* Primary Filters */}
              <div className="flex flex-col md:flex-row gap-4">
                {/* Search */}
                <div className="flex-1">
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
                    <Input
                      placeholder="Search by company or contact name..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="pl-10"
                    />
                  </div>
                </div>

                {/* Source Filter */}
                <Select value={sourceFilter} onValueChange={setSourceFilter}>
                  <SelectTrigger className="w-full md:w-[160px]">
                    <SelectValue placeholder="Source" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Sources</SelectItem>
                    <SelectItem value="LinkedIn">LinkedIn</SelectItem>
                    <SelectItem value="Google Maps">Google Maps</SelectItem>
                    <SelectItem value="Instagram">Instagram</SelectItem>
                    <SelectItem value="Manual">Manual</SelectItem>
                  </SelectContent>
                </Select>

                {/* Status Filter */}
                <Select value={statusFilter} onValueChange={setStatusFilter}>
                  <SelectTrigger className="w-full md:w-[160px]">
                    <SelectValue placeholder="Status" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Statuses</SelectItem>
                    <SelectItem value="Not contacted">Not contacted</SelectItem>
                    <SelectItem value="Contacted">Contacted</SelectItem>
                    <SelectItem value="Responded">Responded</SelectItem>
                    <SelectItem value="Converted">Converted</SelectItem>
                    <SelectItem value="Unqualified">Unqualified</SelectItem>
                  </SelectContent>
                </Select>

                {/* Email Filter */}
                <Select value={emailFilter} onValueChange={setEmailFilter}>
                  <SelectTrigger className="w-full md:w-[160px]">
                    <SelectValue placeholder="Email" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Leads</SelectItem>
                    <SelectItem value="with-email">With Email</SelectItem>
                    <SelectItem value="without-email">Without Email</SelectItem>
                  </SelectContent>
                </Select>

                {/* Show Advanced Filters */}
                <Button
                  variant={showAdvancedFilters ? 'default' : 'outline'}
                  onClick={() => setShowAdvancedFilters(!showAdvancedFilters)}
                >
                  ⚙️ More Filters
                </Button>

                {/* Create Button */}
                <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
                  <DialogTrigger asChild>
                    <Button>
                      <Plus className="h-4 w-4 mr-2" />
                      Add Lead
                    </Button>
                  </DialogTrigger>
                  <DialogContent className="max-w-2xl">
                    <form onSubmit={handleCreateLead}>
                      <DialogHeader>
                        <DialogTitle>Create New Lead</DialogTitle>
                        <DialogDescription>
                          Add a new lead to your database
                        </DialogDescription>
                      </DialogHeader>
                      <div className="grid grid-cols-2 gap-4 py-4">
                        <div className="col-span-2">
                          <Label htmlFor="company_name">Company Name *</Label>
                          <Input id="company_name" name="company_name" required />
                        </div>
                        <div>
                          <Label htmlFor="website">Website</Label>
                          <Input id="website" name="website" type="url" />
                        </div>
                        <div>
                          <Label htmlFor="linkedin_url">LinkedIn URL</Label>
                          <Input id="linkedin_url" name="linkedin_url" type="url" />
                        </div>
                        <div>
                          <Label htmlFor="contact_name">Contact Name</Label>
                          <Input id="contact_name" name="contact_name" />
                        </div>
                        <div>
                          <Label htmlFor="contact_title">Contact Title</Label>
                          <Input id="contact_title" name="contact_title" />
                        </div>
                        <div>
                          <Label htmlFor="location_city">City</Label>
                          <Input id="location_city" name="location_city" />
                        </div>
                        <div>
                          <Label htmlFor="phone_public">Phone</Label>
                          <Input id="phone_public" name="phone_public" type="tel" />
                        </div>
                        <div>
                          <Label htmlFor="email_found">Email</Label>
                          <Input id="email_found" name="email_found" type="email" />
                        </div>
                        <div>
                          <Label htmlFor="source">Source</Label>
                          <Select name="source" defaultValue="Manual">
                            <SelectTrigger>
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="Manual">Manual</SelectItem>
                              <SelectItem value="LinkedIn">LinkedIn</SelectItem>
                              <SelectItem value="Google Maps">Google Maps</SelectItem>
                              <SelectItem value="Instagram">Instagram</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                      </div>
                      <DialogFooter>
                        <Button type="submit" disabled={createMutation.isPending}>
                          {createMutation.isPending ? 'Creating...' : 'Create Lead'}
                        </Button>
                      </DialogFooter>
                    </form>
                  </DialogContent>
                </Dialog>
              </div>

              {/* Advanced Filters */}
              {showAdvancedFilters && (
                <div className="pt-4 border-t space-y-4">
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    {/* Email Confidence Filter */}
                    <div>
                      <label className="text-sm font-medium text-gray-700 mb-1 block">Email Confidence</label>
                      <Select value={confidenceFilter} onValueChange={setConfidenceFilter}>
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="All Confidence" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="all">All Levels</SelectItem>
                          <SelectItem value="HIGH">High Confidence</SelectItem>
                          <SelectItem value="MEDIUM">Medium Confidence</SelectItem>
                          <SelectItem value="LOW">Low Confidence</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>

                    {/* City Filter */}
                    <div>
                      <label className="text-sm font-medium text-gray-700 mb-1 block">City</label>
                      <Input
                        placeholder="Filter by city..."
                        value={cityFilter}
                        onChange={(e) => setCityFilter(e.target.value)}
                      />
                    </div>

                    {/* Clear Filters */}
                    <div className="flex items-end">
                      <Button
                        variant="outline"
                        className="w-full"
                        onClick={() => {
                          setSearchQuery('');
                          setSourceFilter('all');
                          setStatusFilter('all');
                          setEmailFilter('all');
                          setConfidenceFilter('all');
                          setCityFilter('');
                          setShowAdvancedFilters(false);
                        }}
                      >
                        Clear All Filters
                      </Button>
                    </div>

                    {/* Export Button */}
                    <div className="flex items-end">
                      <Button
                        variant="outline"
                        className="w-full"
                        onClick={exportToCSV}
                        disabled={!leadsData?.items || leadsData.items.length === 0}
                      >
                        <Download className="h-4 w-4 mr-2" />
                        Export CSV
                      </Button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Leads Table */}
        <Card>
          <CardHeader>
            <CardTitle>
              {leadsData?.total || 0} Leads
            </CardTitle>
            <CardDescription>
              View and manage all your leads
            </CardDescription>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="text-center py-12">Loading leads...</div>
            ) : leadsData?.items.length === 0 ? (
              <div className="text-center py-12 text-gray-500">
                <p>No leads found. Create your first lead to get started!</p>
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Company</TableHead>
                    <TableHead>Contact</TableHead>
                    <TableHead>Phone</TableHead>
                    <TableHead>Email</TableHead>
                    <TableHead>Website</TableHead>
                    <TableHead>Source</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {leadsData?.items.map((lead) => (
                    <TableRow key={lead.id}>
                      <TableCell>
                        <div>
                          <div className="font-medium">{lead.company_name}</div>
                          {lead.location_city && (
                            <div className="text-sm text-gray-500">{lead.location_city}</div>
                          )}
                        </div>
                      </TableCell>
                      <TableCell>
                        {lead.contact_name ? (
                          <div>
                            <div>{lead.contact_name}</div>
                            {lead.contact_title && (
                              <div className="text-sm text-gray-500">{lead.contact_title}</div>
                            )}
                          </div>
                        ) : (
                          <span className="text-gray-400">—</span>
                        )}
                      </TableCell>
                      <TableCell>
                        {lead.phone_public ? (
                          <div className="flex items-center gap-2">
                            <Phone className="h-4 w-4 text-gray-400" />
                            <a 
                              href={`tel:${lead.phone_public}`}
                              className="text-sm hover:text-blue-600 hover:underline"
                            >
                              {lead.phone_public}
                            </a>
                          </div>
                        ) : (
                          <span className="text-gray-400">—</span>
                        )}
                      </TableCell>
                      <TableCell>
                        {lead.email_found ? (
                          <div className="flex items-center gap-2">
                            <Mail className="h-4 w-4 text-gray-400" />
                            <a 
                              href={`mailto:${lead.email_found}`}
                              className="text-sm hover:text-blue-600 hover:underline"
                            >
                              {lead.email_found}
                            </a>
                          </div>
                        ) : (
                          <span className="text-gray-400">—</span>
                        )}
                      </TableCell>
                      <TableCell>
                        {lead.website ? (
                          <a
                            href={lead.website.startsWith('http') ? lead.website : `https://${lead.website}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-sm text-blue-600 hover:underline flex items-center gap-1"
                          >
                            {lead.website.replace(/^https?:\/\//, '').substring(0, 20)}
                            {lead.website.length > 20 && '...'}
                            <ExternalLink className="h-3 w-3" />
                          </a>
                        ) : (
                          <span className="text-gray-400">—</span>
                        )}
                      </TableCell>
                      <TableCell>{getSourceBadge(lead.source)}</TableCell>
                      <TableCell>{getStatusBadge(lead.outreach_status)}</TableCell>
                      <TableCell className="text-right">
                        <div className="flex justify-end gap-2">
                          <Dialog
                            open={editingLead?.id === lead.id}
                            onOpenChange={(open) => !open && setEditingLead(null)}
                          >
                            <DialogTrigger asChild>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => setEditingLead(lead)}
                              >
                                <Edit className="h-4 w-4" />
                              </Button>
                            </DialogTrigger>
                            <DialogContent>
                              <form onSubmit={handleUpdateLead}>
                                <DialogHeader>
                                  <DialogTitle>Edit Lead</DialogTitle>
                                </DialogHeader>
                                <div className="grid gap-4 py-4">
                                  <div>
                                    <Label htmlFor="edit_company_name">Company Name</Label>
                                    <Input
                                      id="edit_company_name"
                                      name="company_name"
                                      defaultValue={lead.company_name}
                                      required
                                    />
                                  </div>
                                  <div>
                                    <Label htmlFor="edit_contact_name">Contact Name</Label>
                                    <Input
                                      id="edit_contact_name"
                                      name="contact_name"
                                      defaultValue={lead.contact_name || ''}
                                    />
                                  </div>
                                  <div>
                                    <Label htmlFor="edit_email">Email</Label>
                                    <Input
                                      id="edit_email"
                                      name="email_found"
                                      type="email"
                                      defaultValue={lead.email_found || ''}
                                    />
                                  </div>
                                  <div>
                                    <Label htmlFor="edit_status">Outreach Status</Label>
                                    <Select name="outreach_status" defaultValue={lead.outreach_status}>
                                      <SelectTrigger>
                                        <SelectValue />
                                      </SelectTrigger>
                                      <SelectContent>
                                        <SelectItem value="Not contacted">Not contacted</SelectItem>
                                        <SelectItem value="Contacted">Contacted</SelectItem>
                                        <SelectItem value="Responded">Responded</SelectItem>
                                        <SelectItem value="Converted">Converted</SelectItem>
                                        <SelectItem value="Unqualified">Unqualified</SelectItem>
                                      </SelectContent>
                                    </Select>
                                  </div>
                                </div>
                                <DialogFooter>
                                  <Button type="submit" disabled={updateMutation.isPending}>
                                    {updateMutation.isPending ? 'Saving...' : 'Save Changes'}
                                  </Button>
                                </DialogFooter>
                              </form>
                            </DialogContent>
                          </Dialog>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => {
                              if (confirm('Are you sure you want to delete this lead?')) {
                                deleteMutation.mutate(lead.id);
                              }
                            }}
                          >
                            <Trash2 className="h-4 w-4 text-red-500" />
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
