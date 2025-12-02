'use client';

import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/stores/auth-store';
import { scrapingAPI, ScrapingJob } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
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
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Plus, Play, Clock, CheckCircle, XCircle, Linkedin, MapPin, Instagram } from 'lucide-react';
import { toast } from 'sonner';
import { AppLayout } from '@/components/layout/app-layout';

export default function ScrapingPage() {
  // All hooks must be called first, before any conditional logic
  const router = useRouter();
  const queryClient = useQueryClient();
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [selectedPlatform, setSelectedPlatform] = useState<'linkedin' | 'google_maps' | 'instagram'>('linkedin');
  
  // Auth store - must be called before any conditional returns
  const { user } = useAuthStore();

  // Check authentication
  useEffect(() => {
    if (!user) {
      router.push('/login');
    }
  }, [user, router]);

  // Fetch scraping jobs with optimized refresh
  const { data: jobsData, isLoading, isFetching } = useQuery({
    queryKey: ['scraping-jobs'],
    queryFn: () => scrapingAPI.getJobs({ limit: 50, skip: 0 }),
    enabled: !!user,
    refetchInterval: 30000, // Refresh every 30 seconds (was 5 seconds)
    staleTime: 20000, // Consider data fresh for 20 seconds
  });

  // Create LinkedIn job mutation
  const createLinkedInMutation = useMutation({
    mutationFn: scrapingAPI.createLinkedInJob,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['scraping-jobs'] });
      setIsCreateDialogOpen(false);
      toast.success('LinkedIn scraping job created!');
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create job');
    },
  });

  // Create Google Maps job mutation
  const createGoogleMapsMutation = useMutation({
    mutationFn: scrapingAPI.createGoogleMapsJob,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['scraping-jobs'] });
      setIsCreateDialogOpen(false);
      toast.success('Google Maps scraping job created!');
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create job');
    },
  });

  // Create Instagram job mutation
  const createInstagramMutation = useMutation({
    mutationFn: scrapingAPI.createInstagramJob,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['scraping-jobs'] });
      setIsCreateDialogOpen(false);
      toast.success('Instagram scraping job created!');
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create job');
    },
  });

  // Run job mutation
  const runJobMutation = useMutation({
    mutationFn: scrapingAPI.runJob,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['scraping-jobs'] });
      toast.success('Job started!');
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to start job');
    },
  });

  const handleCreateJob = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);

    if (selectedPlatform === 'linkedin') {
      const data = {
        search_query: formData.get('search_query') as string,
        location: formData.get('location') as string || undefined,
        max_results: parseInt(formData.get('max_results') as string) || 50,
      };
      createLinkedInMutation.mutate(data);
    } else if (selectedPlatform === 'google_maps') {
      const data = {
        search_query: formData.get('search_query') as string,
        location: formData.get('location') as string,
        max_results: parseInt(formData.get('max_results') as string) || 50,
      };
      createGoogleMapsMutation.mutate(data);
    } else if (selectedPlatform === 'instagram') {
      const hashtags = (formData.get('hashtags') as string).split(',').map(h => h.trim()).join(',');
      const data = {
        search_query: hashtags,
        search_type: 'hashtag' as const,
        max_results: parseInt(formData.get('max_results') as string) || 50,
      };
      createInstagramMutation.mutate(data);
    }
  };

  const getStatusBadge = (status: string) => {
    const variants: Record<string, { variant: 'default' | 'secondary' | 'destructive' | 'outline'; icon: any }> = {
      'PENDING': { variant: 'outline', icon: Clock },
      'RUNNING': { variant: 'secondary', icon: Play },
      'COMPLETED': { variant: 'default', icon: CheckCircle },
      'FAILED': { variant: 'destructive', icon: XCircle },
      'CANCELLED': { variant: 'outline', icon: XCircle },
    };
    const config = variants[status] || variants['PENDING'];
    const Icon = config.icon;
    return (
      <Badge variant={config.variant} className="flex items-center gap-1 w-fit">
        <Icon className="h-3 w-3" />
        {status}
      </Badge>
    );
  };

  const getPlatformIcon = (platform: string) => {
    const icons: Record<string, any> = {
      'LinkedIn': Linkedin,
      'Google Maps': MapPin,
      'Instagram': Instagram,
    };
    const Icon = icons[platform] || MapPin;
    return <Icon className="h-4 w-4" />;
  };

  return (
    <AppLayout activeRoute="/scraping">
      <div className="space-y-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Web Scraping</h1>
          <p className="text-gray-600 mt-2">Create and manage scraping jobs to collect leads</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Total Jobs</CardDescription>
              <CardTitle className="text-3xl">{jobsData?.total || 0}</CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Running</CardDescription>
              <CardTitle className="text-3xl text-blue-600">
                {jobsData?.items?.filter(j => j.status === 'RUNNING').length || 0}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Completed</CardDescription>
              <CardTitle className="text-3xl text-green-600">
                {jobsData?.items?.filter(j => j.status === 'COMPLETED').length || 0}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Failed</CardDescription>
              <CardTitle className="text-3xl text-red-600">
                {jobsData?.items?.filter(j => j.status === 'FAILED').length || 0}
              </CardTitle>
            </CardHeader>
          </Card>
        </div>

        {/* Create Job Button */}
        <div className="mb-6">
          <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
            <DialogTrigger asChild>
              <Button size="lg">
                <Plus className="h-4 w-4 mr-2" />
                Create Scraping Job
              </Button>
            </DialogTrigger>
            <DialogContent className="max-w-2xl">
              <form onSubmit={handleCreateJob}>
                <DialogHeader>
                  <DialogTitle>Create New Scraping Job</DialogTitle>
                  <DialogDescription>
                    Choose a platform and configure your scraping parameters
                  </DialogDescription>
                </DialogHeader>
                
                <Tabs value={selectedPlatform} onValueChange={(v: any) => setSelectedPlatform(v)} className="mt-4">
                  <TabsList className="grid w-full grid-cols-3">
                    <TabsTrigger value="linkedin">
                      <Linkedin className="h-4 w-4 mr-2" />
                      LinkedIn
                    </TabsTrigger>
                    <TabsTrigger value="google_maps">
                      <MapPin className="h-4 w-4 mr-2" />
                      Google Maps
                    </TabsTrigger>
                    <TabsTrigger value="instagram">
                      <Instagram className="h-4 w-4 mr-2" />
                      Instagram
                    </TabsTrigger>
                  </TabsList>

                  <TabsContent value="linkedin" className="space-y-4">
                    <div>
                      <Label htmlFor="search_query">Search Query *</Label>
                      <Input
                        id="search_query"
                        name="search_query"
                        placeholder="e.g., Marketing Manager"
                        required
                      />
                    </div>
                    <div>
                      <Label htmlFor="location">Location</Label>
                      <Input
                        id="location"
                        name="location"
                        placeholder="e.g., San Francisco, CA"
                      />
                    </div>
                    <div>
                      <Label htmlFor="max_results">Max Results</Label>
                      <Input
                        id="max_results"
                        name="max_results"
                        type="number"
                        defaultValue={50}
                        min={1}
                        max={500}
                      />
                    </div>
                  </TabsContent>

                  <TabsContent value="google_maps" className="space-y-4">
                    <div>
                      <Label htmlFor="search_query">Business Type *</Label>
                      <Input
                        id="search_query"
                        name="search_query"
                        placeholder="e.g., Coffee Shop"
                        required
                      />
                    </div>
                    <div>
                      <Label htmlFor="location">Location *</Label>
                      <Input
                        id="location"
                        name="location"
                        placeholder="e.g., New York, NY"
                        required
                      />
                    </div>
                    <div>
                      <Label htmlFor="max_results">Max Results</Label>
                      <Input
                        id="max_results"
                        name="max_results"
                        type="number"
                        defaultValue={50}
                        min={1}
                        max={500}
                      />
                    </div>
                  </TabsContent>

                  <TabsContent value="instagram" className="space-y-4">
                    <div>
                      <Label htmlFor="hashtags">Hashtags *</Label>
                      <Input
                        id="hashtags"
                        name="hashtags"
                        placeholder="e.g., marketing, business, startup"
                        required
                      />
                      <p className="text-sm text-gray-500 mt-1">Separate multiple hashtags with commas</p>
                    </div>
                    <div>
                      <Label htmlFor="location">Location</Label>
                      <Input
                        id="location"
                        name="location"
                        placeholder="e.g., Los Angeles"
                      />
                    </div>
                    <div>
                      <Label htmlFor="max_results">Max Results</Label>
                      <Input
                        id="max_results"
                        name="max_results"
                        type="number"
                        defaultValue={50}
                        min={1}
                        max={500}
                      />
                    </div>
                  </TabsContent>
                </Tabs>

                <DialogFooter className="mt-6">
                  <Button
                    type="submit"
                    disabled={
                      createLinkedInMutation.isPending ||
                      createGoogleMapsMutation.isPending ||
                      createInstagramMutation.isPending
                    }
                  >
                    Create Job
                  </Button>
                </DialogFooter>
              </form>
            </DialogContent>
          </Dialog>
        </div>

        {/* Jobs Table */}
        <Card>
          <CardHeader>
            <CardTitle>Scraping Jobs</CardTitle>
            <CardDescription>
              View and manage all your scraping jobs
            </CardDescription>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="text-center py-12">Loading jobs...</div>
            ) : !jobsData?.items || jobsData.items.length === 0 ? (
              <div className="text-center py-12 text-gray-500">
                <p>No scraping jobs yet. Create your first job to get started!</p>
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Platform</TableHead>
                    <TableHead>Query</TableHead>
                    <TableHead>Location</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Results</TableHead>
                    <TableHead>Created</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {jobsData?.items.map((job) => (
                    <TableRow key={job.id}>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          {getPlatformIcon(job.platform)}
                          <span>{job.platform}</span>
                        </div>
                      </TableCell>
                      <TableCell className="font-medium">{job.search_query}</TableCell>
                      <TableCell>—</TableCell>
                      <TableCell>{getStatusBadge(job.status)}</TableCell>
                      <TableCell>
                        <span className="font-medium">{job.result_count}</span>
                        <span className="text-gray-500"> / {job.search_query ? 50 : 0}</span>
                      </TableCell>
                      <TableCell className="text-sm text-gray-500">
                        {new Date(job.created_at).toLocaleDateString()}
                      </TableCell>
                      <TableCell className="text-right">
                        {job.status === 'PENDING' && (
                          <Button
                            size="sm"
                            onClick={() => runJobMutation.mutate(job.id)}
                            disabled={runJobMutation.isPending}
                          >
                            <Play className="h-4 w-4 mr-1" />
                            Run
                          </Button>
                        )}
                        {job.status === 'COMPLETED' && (
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => router.push('/leads')}
                          >
                            View Leads
                          </Button>
                        )}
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
