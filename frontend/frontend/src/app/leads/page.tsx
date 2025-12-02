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
import { Plus, Search, Edit, Trash2, Mail, ExternalLink, Download, Phone, Filter, X, Calendar, User, Clock, Grid3x3, List, Building2, MapPin, Briefcase, Star, ChevronRight, FileSpreadsheet, FileText } from 'lucide-react';
import { toast } from 'sonner';
import { AppLayout } from '@/components/layout/app-layout';

export default function LeadsPage() {
  // All hooks must be called first, before any conditional logic
  const router = useRouter();
  const queryClient = useQueryClient();
  
  // State hooks - must be called unconditionally
  const [searchQuery, setSearchQuery] = useState('');
  const [sourceFilter, setSourceFilter] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [emailFilter, setEmailFilter] = useState<string>('all');
  const [confidenceFilter, setConfidenceFilter] = useState<string>('all');
  const [cityFilter, setCityFilter] = useState<string>('');
  const [dateFrom, setDateFrom] = useState<string>('');
  const [dateTo, setDateTo] = useState<string>('');
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [editingLead, setEditingLead] = useState<Lead | null>(null);
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [isExportingSheets, setIsExportingSheets] = useState(false);
  const [viewMode, setViewMode] = useState<'cards' | 'table'>('cards');
  
  // Auth store - must be called before any conditional returns
  const { user } = useAuthStore();

  // Quick date filter presets
  const setDatePreset = (preset: string) => {
    const today = new Date();
    const formatDate = (date: Date) => date.toISOString().split('T')[0];

    switch (preset) {
      case 'today':
        setDateFrom(formatDate(today));
        setDateTo(formatDate(today));
        break;
      case 'yesterday':
        const yesterday = new Date(today);
        yesterday.setDate(yesterday.getDate() - 1);
        setDateFrom(formatDate(yesterday));
        setDateTo(formatDate(yesterday));
        break;
      case 'this-week':
        const weekStart = new Date(today);
        weekStart.setDate(today.getDate() - today.getDay());
        setDateFrom(formatDate(weekStart));
        setDateTo(formatDate(today));
        break;
      case 'this-month':
        const monthStart = new Date(today.getFullYear(), today.getMonth(), 1);
        setDateFrom(formatDate(monthStart));
        setDateTo(formatDate(today));
        break;
      case 'last-30-days':
        const thirtyDaysAgo = new Date(today);
        thirtyDaysAgo.setDate(today.getDate() - 30);
        setDateFrom(formatDate(thirtyDaysAgo));
        setDateTo(formatDate(today));
        break;
      case 'all-time':
        setDateFrom('');
        setDateTo('');
        break;
    }
  };

  // CSV Export Function - Exports ALL filtered leads (with pagination)
  const exportToCSV = async () => {
    setIsExporting(true);
    
    try {
      // Build filter params
      const baseParams: any = {};
      if (searchQuery) baseParams.search = searchQuery;
      if (sourceFilter !== 'all') baseParams.source = sourceFilter;
      if (statusFilter !== 'all') baseParams.status = statusFilter;
      if (cityFilter) baseParams.city = cityFilter;
      if (dateFrom) baseParams.date_from = dateFrom;
      if (dateTo) baseParams.date_to = dateTo;
      
      if (emailFilter === 'with-email') baseParams.has_email = true;
      if (emailFilter === 'without-email') baseParams.has_email = false;
      
      if (confidenceFilter !== 'all' && emailFilter !== 'without-email') {
        baseParams.confidence = confidenceFilter;
      }
      
      console.log('📥 Exporting leads with filters:', baseParams);
      
      // Fetch all leads in batches (max 1000 per request)
      let allLeads: Lead[] = [];
      let currentSkip = 0;
      const batchSize = 1000;
      
      while (true) {
        const params = { ...baseParams, limit: batchSize, skip: currentSkip };
        const batch = await leadsAPI.getLeads(params);
        
        if (!batch?.items || batch.items.length === 0) {
          break; // No more leads
        }
        
        allLeads = allLeads.concat(batch.items);
        console.log(`📦 Fetched batch: ${batch.items.length} leads (total: ${allLeads.length})`);
        
        // If we got less than batchSize, we're done
        if (batch.items.length < batchSize) {
          break;
        }
        
        currentSkip += batchSize;
        
        // Safety limit to prevent infinite loop
        if (currentSkip > 50000) {
          console.warn('⚠️ Reached safety limit of 50k leads');
          break;
        }
      }
      
      if (allLeads.length === 0) {
        toast.error('No leads to export with current filters');
        setIsExporting(false);
        return;
      }

      console.log(`✅ Total leads to export: ${allLeads.length}`);

      const headers = [
        'Company Name',
        'Contact Name',
        'Contact Title',
        'Phone',
        'Email',
        'Email Confidence',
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
        ...allLeads.map(lead => [
          `"${(lead.company_name || '').replace(/"/g, '""')}"`,
          `"${(lead.contact_name || '').replace(/"/g, '""')}"`,
          `"${(lead.contact_title || '').replace(/"/g, '""')}"`,
          `"${(lead.phone_public || '').replace(/"/g, '""')}"`,
          `"${(lead.email_found || '').replace(/"/g, '""')}"`,
          `"${(lead.email_confidence || '').replace(/"/g, '""')}"`,
          `"${(lead.website || '').replace(/"/g, '""')}"`,
          `"${(lead.linkedin_url || '').replace(/"/g, '""')}"`,
          `"${(lead.location_city || '').replace(/"/g, '""')}"`,
          `"${(lead.location_area || '').replace(/"/g, '""')}"`,
          `"${(lead.source || '').replace(/"/g, '""')}"`,
          `"${(lead.outreach_status || '').replace(/"/g, '""')}"`,
          `"${(lead.tags?.join('; ') || '').replace(/"/g, '""')}"`,
          `"${(lead.notes || '').replace(/"/g, '""')}"`,
          `"${new Date(lead.created_at).toLocaleString()}"`
        ].join(','))
      ];

      const csvContent = csvRows.join('\n');
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const link = document.createElement('a');
      const url = URL.createObjectURL(blob);
      
      // Create filename with date and filters
      let filename = 'leads_export';
      if (dateFrom && dateTo) {
        filename += `_${dateFrom}_to_${dateTo}`;
      } else if (dateFrom) {
        filename += `_from_${dateFrom}`;
      } else if (dateTo) {
        filename += `_until_${dateTo}`;
      } else {
        filename += `_${new Date().toISOString().split('T')[0]}`;
      }
      if (sourceFilter !== 'all') {
        filename += `_${sourceFilter.replace(/\s+/g, '_')}`;
      }
      if (statusFilter !== 'all') {
        filename += `_${statusFilter.replace(/\s+/g, '_')}`;
      }
      filename += '.csv';
      
      link.setAttribute('href', url);
      link.setAttribute('download', filename);
      link.style.visibility = 'hidden';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
      
      toast.success(`✅ Exported ${allLeads.length} leads to ${filename}`, {
        duration: 5000,
      });
    } catch (error: any) {
      console.error('Export error:', error);
      toast.error(`Failed to export: ${error.message || 'Unknown error'}`);
    } finally {
      setIsExporting(false);
    }
  };

  // Google Sheets Export Function - Exports directly to Google Sheets
  const exportToGoogleSheets = async () => {
    setIsExportingSheets(true);
    
    try {
      // Build filter params
      const baseParams: any = {};
      if (searchQuery) baseParams.search = searchQuery;
      if (sourceFilter !== 'all') baseParams.source = sourceFilter;
      if (statusFilter !== 'all') baseParams.status = statusFilter;
      if (cityFilter) baseParams.city = cityFilter;
      if (dateFrom) baseParams.date_from = dateFrom;
      if (dateTo) baseParams.date_to = dateTo;
      
      if (emailFilter === 'with-email') baseParams.has_email = true;
      if (emailFilter === 'without-email') baseParams.has_email = false;
      
      if (confidenceFilter !== 'all' && emailFilter !== 'without-email') {
        baseParams.confidence = confidenceFilter;
      }
      
      console.log('📊 Exporting leads to Google Sheets with filters:', baseParams);
      
      // Call backend endpoint
      const token = localStorage.getItem('token');
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/leads/export/google-sheets`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(baseParams)
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to export to Google Sheets');
      }
      
      const result = await response.json();
      
      toast.success(
        <div>
          <div className="font-semibold">✅ Exported to Google Sheets!</div>
          <div className="text-sm mt-1">{result.rows_exported} leads exported</div>
          <a 
            href={result.spreadsheet_url} 
            target="_blank" 
            rel="noopener noreferrer"
            className="text-blue-600 hover:underline text-sm mt-1 block"
          >
            Open in Google Sheets →
          </a>
        </div>,
        { duration: 10000 }
      );
      
      // Also open the sheet in a new tab
      window.open(result.spreadsheet_url, '_blank');
      
    } catch (error: any) {
      console.error('Google Sheets export error:', error);
      if (error.message.includes('not configured')) {
        toast.error('Google Sheets export is not configured. Please contact your administrator.');
      } else {
        toast.error(`Failed to export to Google Sheets: ${error.message || 'Unknown error'}`);
      }
    } finally {
      setIsExportingSheets(false);
    }
  };

  // PDF Export Function - Generates professional PDF report
  const exportToPDF = async () => {
    setIsExporting(true);
    
    try {
      // Build filter params
      const baseParams: any = {};
      if (searchQuery) baseParams.search = searchQuery;
      if (sourceFilter !== 'all') baseParams.source = sourceFilter;
      if (statusFilter !== 'all') baseParams.status = statusFilter;
      if (cityFilter) baseParams.city = cityFilter;
      if (dateFrom) baseParams.date_from = dateFrom;
      if (dateTo) baseParams.date_to = dateTo;
      
      if (emailFilter === 'with-email') baseParams.has_email = true;
      if (emailFilter === 'without-email') baseParams.has_email = false;
      
      if (confidenceFilter !== 'all' && emailFilter !== 'without-email') {
        baseParams.confidence = confidenceFilter;
      }
      
      // Fetch all leads for report
      let allLeads: Lead[] = [];
      let currentSkip = 0;
      const batchSize = 1000;
      
      while (true) {
        const params = { ...baseParams, limit: batchSize, skip: currentSkip };
        const batch = await leadsAPI.getLeads(params);
        
        if (!batch?.items || batch.items.length === 0) break;
        
        allLeads = allLeads.concat(batch.items);
        
        if (batch.items.length < batchSize) break;
        
        currentSkip += batchSize;
        if (currentSkip > 50000) break;
      }
      
      if (allLeads.length === 0) {
        toast.error('No leads to export with current filters');
        setIsExporting(false);
        return;
      }

      // Generate PDF HTML
      const now = new Date();
      const reportDate = now.toLocaleDateString('en-US', { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
      });
      const reportTime = now.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit',
        hour12: true 
      });
      
      // Calculate statistics
      const withEmail = allLeads.filter(l => l.email_found).length;
      const highConfidence = allLeads.filter(l => l.email_confidence === 'High').length;
      const contacted = allLeads.filter(l => l.outreach_status !== 'Not contacted').length;
      
      // Group by source
      const sourceCount: Record<string, number> = {};
      allLeads.forEach(l => {
        sourceCount[l.source] = (sourceCount[l.source] || 0) + 1;
      });

      const reportHTML = `
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="UTF-8">
          <title>Leads Report - ${reportDate}</title>
          <style>
            @page {
              size: A4;
              margin: 15mm;
            }
            
            * {
              margin: 0;
              padding: 0;
              box-sizing: border-box;
            }
            
            body {
              font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
              color: #1e293b;
              line-height: 1.6;
              background: white;
            }
            
            .header {
              background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
              color: white;
              padding: 30px;
              margin-bottom: 30px;
              border-radius: 8px;
            }
            
            .header h1 {
              font-size: 32px;
              margin-bottom: 10px;
              font-weight: 700;
            }
            
            .header .subtitle {
              font-size: 16px;
              opacity: 0.95;
              display: flex;
              justify-content: space-between;
              align-items: center;
              margin-top: 15px;
              padding-top: 15px;
              border-top: 1px solid rgba(255,255,255,0.3);
            }
            
            .stats-grid {
              display: grid;
              grid-template-columns: repeat(4, 1fr);
              gap: 20px;
              margin-bottom: 30px;
            }
            
            .stat-card {
              background: #f8fafc;
              border: 2px solid #e2e8f0;
              border-radius: 8px;
              padding: 20px;
              text-align: center;
            }
            
            .stat-card .label {
              font-size: 13px;
              color: #64748b;
              text-transform: uppercase;
              letter-spacing: 0.5px;
              margin-bottom: 8px;
            }
            
            .stat-card .value {
              font-size: 36px;
              font-weight: 700;
              color: #1e293b;
            }
            
            .stat-card.primary .value { color: #3b82f6; }
            .stat-card.success .value { color: #10b981; }
            .stat-card.warning .value { color: #f59e0b; }
            .stat-card.purple .value { color: #8b5cf6; }
            
            .filters-section {
              background: #fef3c7;
              border-left: 4px solid #f59e0b;
              padding: 15px 20px;
              margin-bottom: 30px;
              border-radius: 4px;
            }
            
            .filters-section h3 {
              color: #92400e;
              font-size: 14px;
              margin-bottom: 8px;
              font-weight: 600;
            }
            
            .filters-section .filter-list {
              color: #78350f;
              font-size: 13px;
            }
            
            .table-container {
              margin-top: 30px;
            }
            
            .table-title {
              font-size: 20px;
              font-weight: 600;
              margin-bottom: 15px;
              color: #1e293b;
            }
            
            table {
              width: 100%;
              border-collapse: collapse;
              font-size: 11px;
              background: white;
              box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            }
            
            thead {
              background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
              color: white;
            }
            
            th {
              padding: 12px 8px;
              text-align: left;
              font-weight: 600;
              text-transform: uppercase;
              font-size: 10px;
              letter-spacing: 0.5px;
            }
            
            tbody tr {
              border-bottom: 1px solid #e2e8f0;
            }
            
            tbody tr:nth-child(even) {
              background: #f8fafc;
            }
            
            tbody tr:hover {
              background: #f1f5f9;
            }
            
            td {
              padding: 10px 8px;
              vertical-align: top;
            }
            
            .badge {
              display: inline-block;
              padding: 3px 8px;
              border-radius: 12px;
              font-size: 9px;
              font-weight: 600;
              text-transform: uppercase;
              letter-spacing: 0.3px;
            }
            
            .badge.email-high {
              background: #d1fae5;
              color: #065f46;
            }
            
            .badge.email-medium {
              background: #fef3c7;
              color: #92400e;
            }
            
            .badge.email-low {
              background: #fee2e2;
              color: #991b1b;
            }
            
            .badge.status-contacted {
              background: #dbeafe;
              color: #1e40af;
            }
            
            .badge.status-responded {
              background: #d1fae5;
              color: #065f46;
            }
            
            .badge.status-converted {
              background: #e9d5ff;
              color: #6b21a8;
            }
            
            .footer {
              margin-top: 40px;
              padding-top: 20px;
              border-top: 2px solid #e2e8f0;
              text-align: center;
              color: #64748b;
              font-size: 11px;
            }
            
            .footer .company-name {
              font-weight: 600;
              color: #1e293b;
              font-size: 13px;
              margin-bottom: 5px;
            }
            
            @media print {
              body {
                print-color-adjust: exact;
                -webkit-print-color-adjust: exact;
              }
              
              .header {
                break-inside: avoid;
              }
              
              .stats-grid {
                break-inside: avoid;
              }
              
              .stat-card {
                break-inside: avoid;
              }
              
              table {
                page-break-inside: auto;
              }
              
              tr {
                page-break-inside: avoid;
                page-break-after: auto;
              }
              
              thead {
                display: table-header-group;
              }
            }
          </style>
        </head>
        <body>
          <div class="header">
            <h1>📊 Leads Report</h1>
            <div class="subtitle">
              <div>
                <strong>Triverse Solutions</strong> - Lead Generation Platform
              </div>
              <div>
                ${reportDate} at ${reportTime}
              </div>
            </div>
          </div>

          <div class="stats-grid">
            <div class="stat-card primary">
              <div class="label">Total Leads</div>
              <div class="value">${allLeads.length}</div>
            </div>
            <div class="stat-card success">
              <div class="label">With Email</div>
              <div class="value">${withEmail}</div>
            </div>
            <div class="stat-card warning">
              <div class="label">High Confidence</div>
              <div class="value">${highConfidence}</div>
            </div>
            <div class="stat-card purple">
              <div class="label">Contacted</div>
              <div class="value">${contacted}</div>
            </div>
          </div>

          ${Object.keys(baseParams).length > 0 ? `
          <div class="filters-section">
            <h3>📌 Active Filters Applied</h3>
            <div class="filter-list">
              ${searchQuery ? `• Search: "${searchQuery}"<br>` : ''}
              ${sourceFilter !== 'all' ? `• Source: ${sourceFilter}<br>` : ''}
              ${statusFilter !== 'all' ? `• Status: ${statusFilter}<br>` : ''}
              ${cityFilter ? `• City: ${cityFilter}<br>` : ''}
              ${emailFilter !== 'all' ? `• Email: ${emailFilter}<br>` : ''}
              ${confidenceFilter !== 'all' ? `• Confidence: ${confidenceFilter}<br>` : ''}
              ${dateFrom ? `• From Date: ${dateFrom}<br>` : ''}
              ${dateTo ? `• To Date: ${dateTo}<br>` : ''}
            </div>
          </div>
          ` : ''}

          <div class="table-container">
            <div class="table-title">Lead Details (${allLeads.length} records)</div>
            <table>
              <thead>
                <tr>
                  <th style="width: 15%;">Company</th>
                  <th style="width: 12%;">Contact</th>
                  <th style="width: 18%;">Email</th>
                  <th style="width: 10%;">Phone</th>
                  <th style="width: 12%;">Location</th>
                  <th style="width: 10%;">Source</th>
                  <th style="width: 10%;">Confidence</th>
                  <th style="width: 13%;">Status</th>
                </tr>
              </thead>
              <tbody>
                ${allLeads.map(lead => `
                  <tr>
                    <td style="font-weight: 600;">${lead.company_name || 'N/A'}</td>
                    <td>
                      ${lead.contact_name || 'N/A'}
                      ${lead.contact_title ? `<br><span style="color: #64748b; font-size: 10px;">${lead.contact_title}</span>` : ''}
                    </td>
                    <td style="font-size: 10px;">
                      ${lead.email_found || '<span style="color: #94a3b8;">No email</span>'}
                    </td>
                    <td style="font-size: 10px;">
                      ${lead.phone_public || '<span style="color: #94a3b8;">—</span>'}
                    </td>
                    <td style="font-size: 10px;">
                      ${lead.location_city || 'N/A'}
                      ${lead.location_area ? `<br><span style="color: #64748b;">${lead.location_area}</span>` : ''}
                    </td>
                    <td>
                      <span style="font-size: 10px; color: #475569;">${lead.source}</span>
                    </td>
                    <td>
                      ${lead.email_confidence ? 
                        `<span class="badge email-${lead.email_confidence.toLowerCase()}">${lead.email_confidence}</span>` : 
                        '<span style="color: #94a3b8; font-size: 10px;">—</span>'
                      }
                    </td>
                    <td>
                      <span class="badge status-${lead.outreach_status.toLowerCase().replace(/\s+/g, '-')}">${lead.outreach_status}</span>
                    </td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>

          <div class="footer">
            <div class="company-name">Triverse Solutions</div>
            <div>
              © ${new Date().getFullYear()} Triverse Solutions. All rights reserved.<br>
              This report contains confidential business information.
            </div>
          </div>
        </body>
        </html>
      `;

      // Create blob and download
      const blob = new Blob([reportHTML], { type: 'text/html' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `leads_report_${now.toISOString().split('T')[0]}_${now.getHours()}-${now.getMinutes()}.html`;
      a.click();
      window.URL.revokeObjectURL(url);
      
      toast.success(
        <div>
          <div className="font-semibold">✅ PDF Report Generated!</div>
          <div className="text-sm mt-1">Open the HTML file and print to PDF (Ctrl+P)</div>
        </div>,
        { duration: 6000 }
      );
      
    } catch (error: any) {
      console.error('PDF export error:', error);
      toast.error(`Failed to generate report: ${error.message || 'Unknown error'}`);
    } finally {
      setIsExporting(false);
    }
  };

  // Check authentication
  useEffect(() => {
    if (!user) {
      router.push('/login');
    }
  }, [user, router]);

  // Fetch leads with optimized caching
  const { data: leadsData, isLoading, isFetching } = useQuery({
    queryKey: ['leads', searchQuery, sourceFilter, statusFilter, emailFilter, confidenceFilter, cityFilter, dateFrom, dateTo],
    queryFn: async () => {
      const params: any = { limit: 100, skip: 0 };
      if (searchQuery) params.search = searchQuery;
      if (sourceFilter !== 'all') params.source = sourceFilter;
      if (statusFilter !== 'all') params.status = statusFilter;
      if (cityFilter) params.city = cityFilter;
      if (dateFrom) params.date_from = dateFrom;
      if (dateTo) params.date_to = dateTo;
      
      // Email filter
      if (emailFilter === 'with-email') params.has_email = true;
      if (emailFilter === 'without-email') params.has_email = false;
      
      // Confidence filter (requires has_email to be true)
      if (confidenceFilter !== 'all' && emailFilter !== 'without-email') {
        params.confidence = confidenceFilter;
      }
      
      console.log('API Request Params:', params);
      console.log('Date From:', dateFrom, 'Date To:', dateTo);
      
      return leadsAPI.getLeads(params);
    },
    enabled: !!user,
    staleTime: 2 * 60 * 1000, // Consider data fresh for 2 minutes
    gcTime: 5 * 60 * 1000, // Keep in cache for 5 minutes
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

  const getStatusBadgeVariant = (status: string) => {
    const variants: Record<string, string> = {
      'Not contacted': 'bg-slate-100 text-slate-700 hover:bg-slate-200',
      'Contacted': 'bg-blue-100 text-blue-700 hover:bg-blue-200',
      'Responded': 'bg-green-100 text-green-700 hover:bg-green-200',
      'Converted': 'bg-emerald-100 text-emerald-700 hover:bg-emerald-200',
      'Unqualified': 'bg-red-100 text-red-700 hover:bg-red-200',
    };
    return variants[status] || 'bg-gray-100 text-gray-700';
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

  const getSourceColor = (source: string) => {
    const colors: Record<string, string> = {
      'LinkedIn': 'bg-[#0077B5]/10 text-[#0077B5] border-[#0077B5]/20',
      'Google Maps': 'bg-[#4285F4]/10 text-[#4285F4] border-[#4285F4]/20',
      'Instagram': 'bg-[#E4405F]/10 text-[#E4405F] border-[#E4405F]/20',
      'Manual': 'bg-slate-100 text-slate-600 border-slate-200',
    };
    return colors[source] || 'bg-gray-100 text-gray-600 border-gray-200';
  };

  return (
    <AppLayout activeRoute="/leads">
      <div className="space-y-6">
        {/* Background fetching indicator */}
        {isFetching && !isLoading && (
          <div className="fixed top-20 right-6 z-50 bg-blue-600 text-white px-4 py-2 rounded-lg shadow-lg flex items-center gap-2 animate-slide-down">
            <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
            <span className="text-sm font-medium">Updating...</span>
          </div>
        )}
        
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Lead Management</h1>
            <p className="text-slate-600 mt-1">Professional CRM with advanced filtering and analytics</p>
          </div>
          <div className="flex gap-3">
            <Button 
              onClick={exportToGoogleSheets} 
              variant="default" 
              className="gap-2 bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700"
              disabled={isExportingSheets || !leadsData?.total}
            >
              {isExportingSheets ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  Exporting...
                </>
              ) : (
                <>
                  <FileSpreadsheet size={18} />
                  Export to Sheets
                </>
              )}
            </Button>
            <Button 
              onClick={exportToPDF} 
              variant="default" 
              className="gap-2 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
              disabled={isExporting || !leadsData?.total}
            >
              {isExporting ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  Generating...
                </>
              ) : (
                <>
                  <FileText size={18} />
                  Export PDF Report
                </>
              )}
            </Button>
            <Button 
              onClick={exportToCSV} 
              variant="outline" 
              className="gap-2"
              disabled={isExporting || !leadsData?.total}
            >
              {isExporting ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                  Exporting...
                </>
              ) : (
                <>
                  <Download size={18} />
                  Export CSV
                </>
              )}
            </Button>
            <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
              <DialogTrigger asChild>
                <Button className="gap-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700">
                  <Plus size={18} />
                  Add Lead
                </Button>
              </DialogTrigger>
            </Dialog>
          </div>
        </div>

        {/* Stats Cards - CRM Dashboard */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card className="border-l-4 border-l-blue-500">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600">Total Leads</p>
                  <h3 className="text-2xl font-bold text-slate-900 mt-1">{leadsData?.total || 0}</h3>
                </div>
                <div className="h-12 w-12 bg-blue-100 rounded-full flex items-center justify-center">
                  <User className="h-6 w-6 text-blue-600" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="border-l-4 border-l-green-500">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600">With Email</p>
                  <h3 className="text-2xl font-bold text-slate-900 mt-1">
                    {leadsData?.items?.filter((l: Lead) => l.email_found).length || 0}
                  </h3>
                  <p className="text-xs text-slate-500 mt-1">
                    {leadsData?.total ? Math.round(((leadsData.items?.filter((l: Lead) => l.email_found).length || 0) / leadsData.total) * 100) : 0}% enriched
                  </p>
                </div>
                <div className="h-12 w-12 bg-green-100 rounded-full flex items-center justify-center">
                  <Mail className="h-6 w-6 text-green-600" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="border-l-4 border-l-purple-500">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600">Contacted</p>
                  <h3 className="text-2xl font-bold text-slate-900 mt-1">
                    {leadsData?.items?.filter((l: Lead) => l.outreach_status !== 'Not contacted').length || 0}
                  </h3>
                  <p className="text-xs text-slate-500 mt-1">
                    {leadsData?.total ? Math.round(((leadsData.items?.filter((l: Lead) => l.outreach_status !== 'Not contacted').length || 0) / leadsData.total) * 100) : 0}% reached
                  </p>
                </div>
                <div className="h-12 w-12 bg-purple-100 rounded-full flex items-center justify-center">
                  <Phone className="h-6 w-6 text-purple-600" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="border-l-4 border-l-orange-500">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600">This Month</p>
                  <h3 className="text-2xl font-bold text-slate-900 mt-1">
                    {leadsData?.items?.filter((l: Lead) => {
                      const leadDate = new Date(l.created_at);
                      const now = new Date();
                      return leadDate.getMonth() === now.getMonth() && leadDate.getFullYear() === now.getFullYear();
                    }).length || 0}
                  </h3>
                </div>
                <div className="h-12 w-12 bg-orange-100 rounded-full flex items-center justify-center">
                  <Calendar className="h-6 w-6 text-orange-600" />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Filters and Actions - Professional CRM Style */}
        <Card>
          <CardContent className="p-6">
            <div className="space-y-4">
              {/* Search and Filter Toggle */}
              <div className="flex gap-3">
                <div className="flex-1 relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" size={20} />
                  <Input
                    placeholder="Search by company or contact name..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-10 h-11"
                  />
                </div>
                <Button
                  variant={showAdvancedFilters ? 'default' : 'outline'}
                  onClick={() => setShowAdvancedFilters(!showAdvancedFilters)}
                  className="gap-2 min-w-[120px]"
                >
                  <Filter size={18} />
                  Filters
                  {(searchQuery || sourceFilter !== 'all' || statusFilter !== 'all' || emailFilter !== 'all' || dateFrom || dateTo) && (
                    <Badge variant="destructive" className="ml-1 h-5 w-5 rounded-full p-0 flex items-center justify-center">
                      !
                    </Badge>
                  )}
                </Button>
                {(searchQuery || sourceFilter !== 'all' || statusFilter !== 'all' || emailFilter !== 'all' || dateFrom || dateTo) && (
                  <Button variant="ghost" onClick={() => {
                    setSearchQuery('');
                    setSourceFilter('all');
                    setStatusFilter('all');
                    setEmailFilter('all');
                    setConfidenceFilter('all');
                    setCityFilter('');
                    setDateFrom('');
                    setDateTo('');
                  }} className="gap-2">
                    <X size={18} />
                    Clear
                  </Button>
                )}
              </div>

              {/* Expanded Filters */}
              {showAdvancedFilters && (
                <div className="space-y-4 pt-4 border-t">
                  {/* Quick Date Filters */}
                  <div>
                    <label className="text-sm font-medium text-slate-700 mb-2 block">
                      Quick Date Filters
                    </label>
                    <div className="flex flex-wrap gap-2">
                      {[
                        { label: 'Today', value: 'today' },
                        { label: 'Yesterday', value: 'yesterday' },
                        { label: 'This Week', value: 'this-week' },
                        { label: 'This Month', value: 'this-month' },
                        { label: 'Last 30 Days', value: 'last-30-days' },
                        { label: 'All Time', value: 'all-time' },
                      ].map((preset) => (
                        <Button
                          key={preset.value}
                          variant="outline"
                          size="sm"
                          onClick={() => setDatePreset(preset.value)}
                          className="gap-1"
                        >
                          <Clock size={14} />
                          {preset.label}
                        </Button>
                      ))}
                    </div>
                  </div>

                  {/* Custom Date Range and Other Filters */}
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-4">
                    <div>
                      <label className="text-sm font-medium text-slate-700">From Date</label>
                      <Input
                        type="date"
                        value={dateFrom}
                        onChange={(e) => setDateFrom(e.target.value)}
                        className="mt-1.5"
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-slate-700">To Date</label>
                      <Input
                        type="date"
                        value={dateTo}
                        onChange={(e) => setDateTo(e.target.value)}
                        className="mt-1.5"
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-slate-700">Source</label>
                      <Select value={sourceFilter} onValueChange={setSourceFilter}>
                        <SelectTrigger className="mt-1.5">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="all">All Sources</SelectItem>
                          <SelectItem value="LinkedIn">LinkedIn</SelectItem>
                          <SelectItem value="Google Maps">Google Maps</SelectItem>
                          <SelectItem value="Instagram">Instagram</SelectItem>
                          <SelectItem value="Manual">Manual</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <label className="text-sm font-medium text-slate-700">Status</label>
                      <Select value={statusFilter} onValueChange={setStatusFilter}>
                        <SelectTrigger className="mt-1.5">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="all">All Statuses</SelectItem>
                          <SelectItem value="Not contacted">Not Contacted</SelectItem>
                          <SelectItem value="Contacted">Contacted</SelectItem>
                          <SelectItem value="Responded">Responded</SelectItem>
                          <SelectItem value="Converted">Converted</SelectItem>
                          <SelectItem value="Unqualified">Unqualified</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <label className="text-sm font-medium text-slate-700">Email Status</label>
                      <Select value={emailFilter} onValueChange={setEmailFilter}>
                        <SelectTrigger className="mt-1.5">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="all">All</SelectItem>
                          <SelectItem value="with-email">With Email</SelectItem>
                          <SelectItem value="without-email">Without Email</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <label className="text-sm font-medium text-slate-700">City</label>
                      <Input
                        placeholder="Filter by city..."
                        value={cityFilter}
                        onChange={(e) => setCityFilter(e.target.value)}
                        className="mt-1.5"
                      />
                    </div>
                  </div>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Create Lead Dialog */}
        <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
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

        {/* Leads Display - Cards or Table */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="text-2xl">
                  {leadsData?.total || 0} Leads
                </CardTitle>
                <CardDescription className="mt-1">
                  {viewMode === 'cards' ? 'Card view for detailed information' : 'Table view for quick scanning'}
                </CardDescription>
              </div>
              {/* View Toggle */}
              <div className="flex gap-2 bg-slate-100 p-1 rounded-lg">
                <button
                  onClick={() => setViewMode('cards')}
                  className={`flex items-center gap-2 px-4 py-2 rounded-md transition-all ${
                    viewMode === 'cards' 
                      ? 'bg-white shadow-sm text-blue-600 font-medium' 
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  <Grid3x3 size={18} />
                  Cards
                </button>
                <button
                  onClick={() => setViewMode('table')}
                  className={`flex items-center gap-2 px-4 py-2 rounded-md transition-all ${
                    viewMode === 'table' 
                      ? 'bg-white shadow-sm text-blue-600 font-medium' 
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  <List size={18} />
                  Table
                </button>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {isLoading && !leadsData ? (
              /* Initial Load Skeleton - Only show on first load */
              <div className="space-y-4">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="animate-pulse flex space-x-4 p-4 border border-slate-200 rounded-lg">
                    <div className="rounded-lg bg-slate-200 h-12 w-12"></div>
                    <div className="flex-1 space-y-3 py-1">
                      <div className="h-4 bg-slate-200 rounded w-3/4"></div>
                      <div className="h-3 bg-slate-200 rounded w-1/2"></div>
                    </div>
                  </div>
                ))}
              </div>
            ) : leadsData?.items.length === 0 ? (
              <div className="text-center py-16">
                <div className="inline-flex items-center justify-center w-16 h-16 bg-slate-100 rounded-full mb-4">
                  <Building2 className="h-8 w-8 text-slate-400" />
                </div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2">No leads found</h3>
                <p className="text-slate-600 mb-6">
                  {searchQuery || sourceFilter !== 'all' || statusFilter !== 'all' || dateFrom || dateTo
                    ? 'Try adjusting your filters or search query'
                    : 'Start by adding your first lead or importing from sources'}
                </p>
                {(searchQuery || sourceFilter !== 'all' || statusFilter !== 'all' || dateFrom || dateTo) && (
                  <Button variant="outline" onClick={() => {
                    setSearchQuery('');
                    setSourceFilter('all');
                    setStatusFilter('all');
                    setEmailFilter('all');
                    setDateFrom('');
                    setDateTo('');
                  }}>
                    Clear Filters
                  </Button>
                )}
              </div>
            ) : viewMode === 'cards' ? (
              /* CARD VIEW - Beautiful Cards Layout */
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {leadsData?.items.map((lead) => (
                  <div
                    key={lead.id}
                    className="group relative bg-white border border-slate-200 rounded-xl p-5 hover:shadow-lg hover:border-blue-300 transition-all duration-200 overflow-hidden"
                  >
                    {/* Company Header */}
                    <div className="flex items-start justify-between mb-4 gap-2">
                      <div className="flex items-start gap-3 flex-1 min-w-0">
                        <div className="h-12 w-12 rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white font-bold text-lg flex-shrink-0">
                          {(lead.company_name || 'U')[0].toUpperCase()}
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="font-semibold text-slate-900 text-base truncate mb-1" title={lead.company_name}>
                            {lead.company_name || 'Unnamed Company'}
                          </h3>
                          {lead.location_city && (
                            <div className="flex items-center gap-1 text-sm text-slate-500 truncate">
                              <MapPin size={14} className="flex-shrink-0" />
                              <span className="truncate" title={lead.location_city}>{lead.location_city}</span>
                            </div>
                          )}
                        </div>
                      </div>
                      {/* Quick Actions */}
                      <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
                        <Dialog
                          open={editingLead?.id === lead.id}
                          onOpenChange={(open) => !open && setEditingLead(null)}
                        >
                          <DialogTrigger asChild>
                            <button
                              onClick={() => setEditingLead(lead)}
                              className="p-1.5 hover:bg-blue-50 rounded-md transition-colors"
                              title="Edit lead"
                            >
                              <Edit size={16} className="text-blue-600" />
                            </button>
                          </DialogTrigger>
                        </Dialog>
                        <button
                          onClick={() => {
                            if (confirm('Are you sure you want to delete this lead?')) {
                              deleteMutation.mutate(lead.id);
                            }
                          }}
                          className="p-1.5 hover:bg-red-50 rounded-md transition-colors"
                          title="Delete lead"
                        >
                          <Trash2 size={16} className="text-red-500" />
                        </button>
                      </div>
                    </div>

                    {/* Contact Info */}
                    <div className="space-y-2.5 mb-4">
                      {lead.contact_name && (
                        <div className="flex items-center gap-2 text-sm min-w-0">
                          <User size={14} className="text-slate-400 flex-shrink-0" />
                          <div className="flex-1 min-w-0 truncate">
                            <span className="font-medium text-slate-900">{lead.contact_name}</span>
                            {lead.contact_title && (
                              <span className="text-slate-500"> · {lead.contact_title}</span>
                            )}
                          </div>
                        </div>
                      )}
                      
                      {lead.email_found ? (
                        <div className="flex items-center gap-2 text-sm min-w-0">
                          <Mail size={14} className="text-green-500 flex-shrink-0" />
                          <a 
                            href={`mailto:${lead.email_found}`}
                            className="text-blue-600 hover:underline truncate flex-1 min-w-0"
                            title={lead.email_found}
                          >
                            {lead.email_found}
                          </a>
                          {lead.email_confidence && (
                            <Badge variant="outline" className="text-xs flex-shrink-0 whitespace-nowrap">
                              {lead.email_confidence}
                            </Badge>
                          )}
                        </div>
                      ) : (
                        <div className="flex items-center gap-2 text-sm text-slate-400">
                          <Mail size={14} className="flex-shrink-0" />
                          <span className="italic">No email</span>
                        </div>
                      )}

                      {lead.phone_public && (
                        <div className="flex items-center gap-2 text-sm min-w-0">
                          <Phone size={14} className="text-slate-400 flex-shrink-0" />
                          <a 
                            href={`tel:${lead.phone_public}`}
                            className="text-slate-700 hover:text-blue-600 truncate"
                            title={lead.phone_public}
                          >
                            {lead.phone_public}
                          </a>
                        </div>
                      )}

                      {lead.website && (
                        <div className="flex items-center gap-2 text-sm min-w-0">
                          <ExternalLink size={14} className="text-slate-400 flex-shrink-0" />
                          <a
                            href={lead.website.startsWith('http') ? lead.website : `https://${lead.website}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-blue-600 hover:underline truncate flex-1 min-w-0"
                            title={lead.website}
                          >
                            {lead.website.replace(/^https?:\/\//, '').split('/')[0]}
                          </a>
                        </div>
                      )}
                    </div>

                    {/* Tags/Badges */}
                    <div className="flex items-center gap-2 mb-3 flex-wrap">
                      <Badge className={`${getSourceColor(lead.source || 'Manual')} text-xs whitespace-nowrap`}>
                        {lead.source || 'Manual'}
                      </Badge>
                      <Badge className={`${getStatusBadgeVariant(lead.outreach_status || 'Not contacted')} text-xs whitespace-nowrap`}>
                        {lead.outreach_status || 'Not contacted'}
                      </Badge>
                    </div>

                    {/* Footer - Date */}
                    <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                      <div className="flex items-center gap-1">
                        <Calendar size={12} className="flex-shrink-0" />
                        <span className="whitespace-nowrap">{new Date(lead.created_at).toLocaleDateString()}</span>
                      </div>
                      <ChevronRight size={14} className="text-slate-300 group-hover:text-blue-500 transition-colors flex-shrink-0" />
                    </div>

                    {/* Edit Dialog Content */}
                    <Dialog
                      open={editingLead?.id === lead.id}
                      onOpenChange={(open) => !open && setEditingLead(null)}
                    >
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
                  </div>
                ))}
              </div>
            ) : (
              /* TABLE VIEW - Compact Table */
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

        {/* Results Summary */}
        {leadsData && leadsData.items && leadsData.items.length > 0 && (
          <div className="flex items-center justify-between text-sm px-2">
            <div className="text-slate-600">
              Showing <span className="font-semibold text-slate-900">{leadsData.items.length}</span> of{' '}
              <span className="font-semibold text-slate-900">{leadsData.total}</span> total leads
              {(searchQuery || sourceFilter !== 'all' || statusFilter !== 'all' || emailFilter !== 'all' || dateFrom || dateTo) && (
                <span className="ml-2 text-blue-600 font-medium">
                  (filtered)
                </span>
              )}
            </div>
            <div className="text-slate-500">
              💡 Click "Export CSV" to download {dateFrom || dateTo ? 'filtered' : 'all'} leads for your team
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  );
}
