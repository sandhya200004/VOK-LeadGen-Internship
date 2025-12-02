'use client';

import { useEffect, useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/stores/auth-store';
import { enrichmentAPI, leadsAPI } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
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
import { Mail, Sparkles, CheckCircle, Clock, Search, Zap } from 'lucide-react';
import { toast } from 'sonner';
import { AppLayout } from '@/components/layout/app-layout';

export default function EnrichmentPage() {
  // All hooks must be called first, before any conditional logic
  const router = useRouter();
  const queryClient = useQueryClient();
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedLeads, setSelectedLeads] = useState<string[]>([]);
  const [isEnrichingOpen, setIsEnrichingOpen] = useState(false);
  
  // Auth store - must be called before any conditional returns
  const { user } = useAuthStore();

  // Check authentication
  useEffect(() => {
    if (!user) {
      router.push('/login');
    }
  }, [user, router]);

  // Fetch enrichment stats - optimized refresh
  const { data: stats, refetch: refetchStats, isFetching } = useQuery({
    queryKey: ['enrichment-stats'],
    queryFn: enrichmentAPI.getStats,
    enabled: !!user,
    refetchInterval: 30000, // Refresh every 30 seconds (was 5 seconds)
    staleTime: 20000, // Consider data fresh for 20 seconds
  });

  // Fetch leads without emails
  const { data: leadsData } = useQuery({
    queryKey: ['leads-no-email', searchQuery],
    queryFn: async () => {
      const response = await leadsAPI.getLeads({
        limit: 100,
        skip: 0,
        search: searchQuery || undefined,
        has_email: false
      });
      return response;
    },
    enabled: !!user,
  });

  // Bulk enrichment mutation
  const enrichMutation = useMutation({
    mutationFn: async (lead_ids: string[]) => {
      if (lead_ids.length === 0) {
        throw new Error('No leads selected');
      }
      return await enrichmentAPI.quickEnrichBulk(
        lead_ids.map(id => parseInt(id)),
        'hunter_io'
      );
    },
    onSuccess: (result: any) => {
      queryClient.invalidateQueries({ queryKey: ['leads'] });
      queryClient.invalidateQueries({ queryKey: ['enrichment-stats'] });
      setSelectedLeads([]);
      setIsEnrichingOpen(false);
      
      toast.success(
        `Enrichment complete! ✅ ${result.enriched} enriched, ${result.skipped} skipped, ${result.failed} failed`
      );
    },
    onError: (error: any) => {
      toast.error(error.message || 'Enrichment failed');
    },
  });

  const handleSelectAll = () => {
    if (leadsData?.items) {
      if (selectedLeads.length === leadsData.items.length) {
        setSelectedLeads([]);
      } else {
        setSelectedLeads(leadsData.items.map(l => String(l.id)));
      }
    }
  };

  const handleSelectLead = (leadId: string) => {
    setSelectedLeads(prev =>
      prev.includes(leadId) ? prev.filter(id => id !== leadId) : [...prev, leadId]
    );
  };

  return (
    <AppLayout activeRoute="/enrichment">
      <div className="space-y-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Email Enrichment</h1>
          <p className="text-gray-600 mt-2">Find and verify email addresses for your leads using Hunter.io</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Total Enriched</CardDescription>
              <CardTitle className="text-3xl text-green-600">{stats?.total_enriched || 0}</CardTitle>
              <p className="text-xs text-gray-500 mt-2">Out of {stats?.total_leads || 0} leads</p>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Success Rate</CardDescription>
              <CardTitle className="text-3xl text-blue-600">{stats?.success_rate || 0}%</CardTitle>
              <p className="text-xs text-gray-500 mt-2">Of total leads</p>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>High Confidence</CardDescription>
              <CardTitle className="text-2xl text-purple-600">
                {stats?.high_confidence || 0}
              </CardTitle>
              <p className="text-xs text-gray-500 mt-2">
                Med: {stats?.medium_confidence || 0} | Low: {stats?.low_confidence || 0}
              </p>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Avg per Job</CardDescription>
              <CardTitle className="text-2xl text-orange-600">{stats?.emails_per_job || 0}</CardTitle>
              <p className="text-xs text-gray-500 mt-2">From {stats?.completed_jobs || 0} jobs</p>
            </CardHeader>
          </Card>
        </div>

        {/* Enrichment Features */}
        <Card className="mb-8">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Sparkles className="h-6 w-6 text-purple-500" />
                <div>
                  <CardTitle>Email Enrichment</CardTitle>
                  <CardDescription className="mt-1">
                    Enrich leads without emails using Hunter.io domain search
                  </CardDescription>
                </div>
              </div>
              <Dialog open={isEnrichingOpen} onOpenChange={setIsEnrichingOpen}>
                <DialogTrigger asChild>
                  <Button>
                    <Zap className="h-4 w-4 mr-2" />
                    Enrich Selected
                  </Button>
                </DialogTrigger>
                <DialogContent>
                  <DialogHeader>
                    <DialogTitle>Confirm Enrichment</DialogTitle>
                    <DialogDescription>
                      This will use Hunter.io to find emails for {selectedLeads.length} leads
                    </DialogDescription>
                  </DialogHeader>
                  <div className="py-4">
                    <p className="text-sm text-gray-600">
                      ⚠️ This action will consume Hunter.io API credits. Make sure you have sufficient balance.
                    </p>
                  </div>
                  <DialogFooter>
                    <Button
                      variant="outline"
                      onClick={() => setIsEnrichingOpen(false)}
                    >
                      Cancel
                    </Button>
                    <Button
                      onClick={() => enrichMutation.mutate(selectedLeads)}
                      disabled={enrichMutation.isPending || selectedLeads.length === 0}
                    >
                      {enrichMutation.isPending ? 'Enriching...' : 'Start Enrichment'}
                    </Button>
                  </DialogFooter>
                </DialogContent>
              </Dialog>
            </div>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* How it works */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h3 className="font-semibold text-blue-900 mb-2">How it works:</h3>
              <ul className="space-y-1 text-sm text-blue-800">
                <li>✅ Extracts domain from lead's website</li>
                <li>✅ Searches Hunter.io database for company emails</li>
                <li>✅ Returns most relevant email addresses</li>
                <li>✅ Updates leads with found emails</li>
              </ul>
            </div>

            {/* Leads to enrich */}
            <div>
              <div className="mb-4">
                <Input
                  placeholder="Search leads without emails..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full"
                />
              </div>

              {leadsData?.items && leadsData.items.length > 0 ? (
                <>
                  <div className="flex items-center justify-between mb-4">
                    <p className="text-sm text-gray-600">
                      Found {leadsData.total} leads without emails
                    </p>
                    <button
                      onClick={handleSelectAll}
                      className="text-sm text-blue-600 hover:underline"
                    >
                      {selectedLeads.length === leadsData.items.length ? 'Deselect All' : 'Select All'}
                    </button>
                  </div>

                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead className="w-12">
                          <input
                            type="checkbox"
                            checked={selectedLeads.length === leadsData.items.length && leadsData.items.length > 0}
                            onChange={handleSelectAll}
                          />
                        </TableHead>
                        <TableHead>Company</TableHead>
                        <TableHead>Website</TableHead>
                        <TableHead>Location</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {leadsData.items.map((lead) => (
                        <TableRow key={lead.id}>
                          <TableCell>
                            <input
                              type="checkbox"
                              checked={selectedLeads.includes(String(lead.id))}
                              onChange={() => handleSelectLead(String(lead.id))}
                            />
                          </TableCell>
                          <TableCell>
                            <div>
                              <p className="font-medium">{lead.company_name}</p>
                              {lead.contact_name && (
                                <p className="text-sm text-gray-500">{lead.contact_name}</p>
                              )}
                            </div>
                          </TableCell>
                          <TableCell>
                            {lead.website ? (
                              <a
                                href={lead.website.startsWith('http') ? lead.website : `https://${lead.website}`}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-blue-600 hover:underline text-sm"
                              >
                                {lead.website.replace(/^https?:\/\/(www\.)?/, '').substring(0, 30)}
                              </a>
                            ) : (
                              <span className="text-gray-400">—</span>
                            )}
                          </TableCell>
                          <TableCell>{lead.location_city || '—'}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </>
              ) : (
                <div className="text-center py-12 text-gray-500">
                  <p>✅ All leads have emails! Great job enriching your database.</p>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* How to use scraper for auto-enrichment */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <CheckCircle className="h-5 w-5 text-green-500" />
              Auto-Enrichment During Scraping
            </CardTitle>
            <CardDescription>
              New leads scraped from Google Maps automatically include emails
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <p className="text-sm text-green-900">
                When you scrape leads from Google Maps, the platform automatically:
              </p>
              <ul className="mt-3 space-y-2 text-sm text-green-800">
                <li>✅ Extracts business name, phone, and website</li>
                <li>✅ Searches website for contact email addresses</li>
                <li>✅ Filters out non-contact emails (noreply, notifications, etc.)</li>
                <li>✅ Saves emails directly to the lead record</li>
              </ul>
            </div>
            <Button
              variant="outline"
              onClick={() => router.push('/scraping')}
            >
              Go to Web Scraping
            </Button>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
