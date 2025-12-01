"use client";

import { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Separator } from "@/components/ui/separator";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { 
  Target, 
  Building2, 
  MapPin, 
  Users, 
  Trash2, 
  Plus, 
  Save, 
  Play, 
  CheckCircle2, 
  XCircle,
  TrendingUp,
  Sparkles,
  AlertCircle
} from "lucide-react";
import { api } from "@/lib/api";

interface ICPConfig {
  cities: string[];
  industries: string[];
  employee_ranges: string[];
}

interface QualifiedLead {
  company_name: string;
  website?: string;
  email?: string;
  city?: string;
  category?: string;
  employee_range?: string;
  digital_maturity?: string;
  has_website: boolean;
  has_social: boolean;
  icp_fit_score: number;
  tier: "A" | "B" | "C";
}

const EMPLOYEE_RANGES = ["1-5", "5-20", "20-50", "50-200", "200+"];

const POPULAR_CITIES = [
  "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Pune", 
  "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Surat"
];

const POPULAR_INDUSTRIES = [
  "IT Services", "Software Development", "Digital Marketing",
  "Consulting", "E-commerce", "Healthcare", "Education",
  "Financial Services", "Real Estate", "Manufacturing"
];

export default function ICPPage() {
  const [icp, setIcp] = useState<ICPConfig>({
    cities: [],
    industries: [],
    employee_ranges: [],
  });

  const [cityInput, setCityInput] = useState("");
  const [industryInput, setIndustryInput] = useState("");
  const [testResults, setTestResults] = useState<QualifiedLead[] | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Add city
  const addCity = (city: string) => {
    const trimmed = city.trim();
    if (trimmed && !icp.cities.includes(trimmed)) {
      setIcp({ ...icp, cities: [...icp.cities, trimmed] });
      setCityInput("");
    }
  };

  // Add industry
  const addIndustry = (industry: string) => {
    const trimmed = industry.trim();
    if (trimmed && !icp.industries.includes(trimmed)) {
      setIcp({ ...icp, industries: [...icp.industries, trimmed] });
      setIndustryInput("");
    }
  };

  // Toggle employee range
  const toggleEmployeeRange = (range: string) => {
    if (icp.employee_ranges.includes(range)) {
      setIcp({
        ...icp,
        employee_ranges: icp.employee_ranges.filter(r => r !== range)
      });
    } else {
      setIcp({
        ...icp,
        employee_ranges: [...icp.employee_ranges, range]
      });
    }
  };

  // Remove item
  const removeCity = (city: string) => {
    setIcp({ ...icp, cities: icp.cities.filter(c => c !== city) });
  };

  const removeIndustry = (industry: string) => {
    setIcp({ ...icp, industries: icp.industries.filter(i => i !== industry) });
  };

  // Validate ICP
  const validateICP = async () => {
    setError("");
    setSuccess("");
    
    try {
      await api.post("/api/icp/validate", icp);
      setSuccess("ICP configuration is valid!");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Invalid ICP configuration");
    }
  };

  // Test with sample data
  const testICP = async () => {
    setError("");
    setSuccess("");
    setIsLoading(true);

    const sampleLeads = [
      {
        company_name: "TechVision Pvt Ltd",
        website: "techvision.com",
        location: "Mumbai, Maharashtra, India",
        category: "IT Services",
        linkedin_url: "linkedin.com/company/techvision"
      },
      {
        company_name: "StartupHub LLP",
        website: "startuphub.io",
        location: "Bangalore, Karnataka, India",
        category: "Consulting",
        instagram_url: "instagram.com/startuphub"
      },
      {
        company_name: "DigitalFirst Agency",
        website: "digitalfirst.in",
        location: "Pune, Maharashtra, India",
        category: "Digital Marketing"
      },
      {
        company_name: "Local Store",
        location: "Delhi, India",
        category: "Retail"
      },
      {
        company_name: "Enterprise Corp",
        website: "enterprise.com",
        location: "Hyderabad, India",
        category: "Enterprise Software",
        linkedin_url: "linkedin.com/company/enterprise"
      }
    ];

    try {
      const response = await api.post("/api/icp/qualify", {
        raw_leads: sampleLeads,
        icp: icp,
        include_tier_c: true
      });
      setTestResults(response.data);
      setSuccess(`Qualified ${response.data.length} leads successfully!`);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to test ICP");
    } finally {
      setIsLoading(false);
    }
  };

  const getTierColor = (tier: string) => {
    switch (tier) {
      case "A": return "bg-green-500";
      case "B": return "bg-blue-500";
      case "C": return "bg-gray-400";
      default: return "bg-gray-300";
    }
  };

  const getMaturityColor = (maturity: string) => {
    switch (maturity?.toLowerCase()) {
      case "high": return "text-green-600";
      case "medium": return "text-blue-600";
      case "low": return "text-gray-500";
      default: return "text-gray-400";
    }
  };

  return (
    <div className="p-6 space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-2">
            <Target className="h-8 w-8 text-primary" />
            ICP Configuration
          </h1>
          <p className="text-muted-foreground mt-1">
            Define your Ideal Customer Profile to qualify leads automatically
          </p>
        </div>
        <div className="flex gap-2">
          <Button onClick={validateICP} variant="outline">
            <CheckCircle2 className="h-4 w-4 mr-2" />
            Validate
          </Button>
          <Button onClick={testICP} disabled={isLoading}>
            <Play className="h-4 w-4 mr-2" />
            Test ICP
          </Button>
        </div>
      </div>

      {/* Alerts */}
      {error && (
        <Alert variant="destructive" className="animate-slide-down">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      
      {success && (
        <Alert className="border-green-500 text-green-700 animate-slide-down">
          <CheckCircle2 className="h-4 w-4" />
          <AlertDescription>{success}</AlertDescription>
        </Alert>
      )}

      <Tabs defaultValue="configure" className="space-y-4">
        <TabsList>
          <TabsTrigger value="configure">
            <Sparkles className="h-4 w-4 mr-2" />
            Configure ICP
          </TabsTrigger>
          <TabsTrigger value="results" disabled={!testResults}>
            <TrendingUp className="h-4 w-4 mr-2" />
            Test Results
          </TabsTrigger>
        </TabsList>

        {/* Configuration Tab */}
        <TabsContent value="configure" className="space-y-6">
          <div className="grid gap-6 md:grid-cols-2">
            {/* Cities Card */}
            <Card className="animate-slide-up">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <MapPin className="h-5 w-5" />
                  Target Cities
                </CardTitle>
                <CardDescription>
                  Select cities where you want to find leads
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Quick Add Popular Cities */}
                <div>
                  <Label className="text-xs text-muted-foreground mb-2 block">Popular Cities</Label>
                  <div className="flex flex-wrap gap-2">
                    {POPULAR_CITIES.map((city) => (
                      <Badge
                        key={city}
                        variant={icp.cities.includes(city) ? "default" : "outline"}
                        className="cursor-pointer hover:bg-primary/90"
                        onClick={() => addCity(city)}
                      >
                        {city}
                      </Badge>
                    ))}
                  </div>
                </div>

                <Separator />

                {/* Custom City Input */}
                <div className="space-y-2">
                  <Label>Add Custom City</Label>
                  <div className="flex gap-2">
                    <Input
                      placeholder="Enter city name..."
                      value={cityInput}
                      onChange={(e) => setCityInput(e.target.value)}
                      onKeyPress={(e) => e.key === "Enter" && addCity(cityInput)}
                    />
                    <Button onClick={() => addCity(cityInput)} size="icon">
                      <Plus className="h-4 w-4" />
                    </Button>
                  </div>
                </div>

                {/* Selected Cities */}
                {icp.cities.length > 0 && (
                  <div className="space-y-2">
                    <Label className="text-xs text-muted-foreground">Selected ({icp.cities.length})</Label>
                    <div className="flex flex-wrap gap-2 p-3 bg-muted rounded-lg">
                      {icp.cities.map((city) => (
                        <Badge key={city} variant="secondary" className="px-3 py-1">
                          {city}
                          <button
                            onClick={() => removeCity(city)}
                            className="ml-2 hover:text-destructive"
                          >
                            <XCircle className="h-3 w-3" />
                          </button>
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Industries Card */}
            <Card className="animate-slide-up" style={{ animationDelay: "0.1s" }}>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Building2 className="h-5 w-5" />
                  Target Industries
                </CardTitle>
                <CardDescription>
                  Define industries that match your ICP
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Quick Add Popular Industries */}
                <div>
                  <Label className="text-xs text-muted-foreground mb-2 block">Popular Industries</Label>
                  <div className="flex flex-wrap gap-2">
                    {POPULAR_INDUSTRIES.map((industry) => (
                      <Badge
                        key={industry}
                        variant={icp.industries.includes(industry) ? "default" : "outline"}
                        className="cursor-pointer hover:bg-primary/90"
                        onClick={() => addIndustry(industry)}
                      >
                        {industry}
                      </Badge>
                    ))}
                  </div>
                </div>

                <Separator />

                {/* Custom Industry Input */}
                <div className="space-y-2">
                  <Label>Add Custom Industry</Label>
                  <div className="flex gap-2">
                    <Input
                      placeholder="Enter industry..."
                      value={industryInput}
                      onChange={(e) => setIndustryInput(e.target.value)}
                      onKeyPress={(e) => e.key === "Enter" && addIndustry(industryInput)}
                    />
                    <Button onClick={() => addIndustry(industryInput)} size="icon">
                      <Plus className="h-4 w-4" />
                    </Button>
                  </div>
                </div>

                {/* Selected Industries */}
                {icp.industries.length > 0 && (
                  <div className="space-y-2">
                    <Label className="text-xs text-muted-foreground">Selected ({icp.industries.length})</Label>
                    <div className="flex flex-wrap gap-2 p-3 bg-muted rounded-lg">
                      {icp.industries.map((industry) => (
                        <Badge key={industry} variant="secondary" className="px-3 py-1">
                          {industry}
                          <button
                            onClick={() => removeIndustry(industry)}
                            className="ml-2 hover:text-destructive"
                          >
                            <XCircle className="h-3 w-3" />
                          </button>
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Employee Ranges Card */}
          <Card className="animate-slide-up" style={{ animationDelay: "0.2s" }}>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="h-5 w-5" />
                Target Company Size
              </CardTitle>
              <CardDescription>
                Select employee ranges for your ideal customers
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                {EMPLOYEE_RANGES.map((range) => (
                  <Button
                    key={range}
                    variant={icp.employee_ranges.includes(range) ? "default" : "outline"}
                    className="h-20 flex flex-col items-center justify-center gap-2"
                    onClick={() => toggleEmployeeRange(range)}
                  >
                    <Users className="h-5 w-5" />
                    <span className="font-semibold">{range}</span>
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Scoring Preview */}
          <Card className="animate-slide-up" style={{ animationDelay: "0.3s" }}>
            <CardHeader>
              <CardTitle>Scoring Rules</CardTitle>
              <CardDescription>How leads are scored against your ICP</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-2 gap-6">
                <div className="space-y-3">
                  <h4 className="font-semibold text-sm text-green-600">Positive Points</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span>City matches ICP</span>
                      <Badge variant="outline">+20</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>Industry matches ICP</span>
                      <Badge variant="outline">+15</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>Employee range matches</span>
                      <Badge variant="outline">+15</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>Has website</span>
                      <Badge variant="outline">+10</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>Has social media</span>
                      <Badge variant="outline">+10</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>High digital maturity</span>
                      <Badge variant="outline">+10</Badge>
                    </div>
                  </div>
                </div>

                <div className="space-y-3">
                  <h4 className="font-semibold text-sm text-red-600">Penalties</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span>Enterprise (200+ employees)</span>
                      <Badge variant="outline">-20</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span>Low digital maturity</span>
                      <Badge variant="outline">-15</Badge>
                    </div>
                  </div>

                  <Separator className="my-4" />

                  <h4 className="font-semibold text-sm">Tier Classification</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex items-center gap-2">
                      <div className="w-3 h-3 rounded-full bg-green-500"></div>
                      <span>Tier A: Score ≥ 70</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <div className="w-3 h-3 rounded-full bg-blue-500"></div>
                      <span>Tier B: Score 50-69</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <div className="w-3 h-3 rounded-full bg-gray-400"></div>
                      <span>Tier C: Score &lt; 50</span>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Results Tab */}
        <TabsContent value="results" className="space-y-4">
          {testResults && (
            <>
              {/* Summary Cards */}
              <div className="grid gap-4 md:grid-cols-4">
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium text-muted-foreground">
                      Total Qualified
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold">{testResults.length}</div>
                  </CardContent>
                </Card>
                
                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium text-muted-foreground">
                      Tier A
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold text-green-600">
                      {testResults.filter(l => l.tier === "A").length}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium text-muted-foreground">
                      Tier B
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold text-blue-600">
                      {testResults.filter(l => l.tier === "B").length}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium text-muted-foreground">
                      Tier C
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold text-gray-500">
                      {testResults.filter(l => l.tier === "C").length}
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Qualified Leads */}
              <div className="grid gap-4 md:grid-cols-2">
                {testResults.map((lead, idx) => (
                  <Card key={idx} className="animate-slide-up" style={{ animationDelay: `${idx * 0.05}s` }}>
                    <CardHeader>
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <CardTitle className="text-lg">{lead.company_name}</CardTitle>
                          <CardDescription className="mt-1">
                            {lead.city && <span>{lead.city}</span>}
                            {lead.category && <span> • {lead.category}</span>}
                          </CardDescription>
                        </div>
                        <Badge className={`${getTierColor(lead.tier)} text-white px-3 py-1`}>
                          Tier {lead.tier}
                        </Badge>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      {/* Score */}
                      <div className="flex items-center justify-between p-3 bg-muted rounded-lg">
                        <span className="font-semibold">ICP Fit Score</span>
                        <span className="text-2xl font-bold">{lead.icp_fit_score}/100</span>
                      </div>

                      {/* Details Grid */}
                      <div className="grid grid-cols-2 gap-3 text-sm">
                        {lead.employee_range && (
                          <div>
                            <Label className="text-xs text-muted-foreground">Company Size</Label>
                            <p className="font-medium">{lead.employee_range} employees</p>
                          </div>
                        )}
                        {lead.digital_maturity && (
                          <div>
                            <Label className="text-xs text-muted-foreground">Digital Maturity</Label>
                            <p className={`font-medium capitalize ${getMaturityColor(lead.digital_maturity)}`}>
                              {lead.digital_maturity}
                            </p>
                          </div>
                        )}
                      </div>

                      {/* Badges */}
                      <div className="flex flex-wrap gap-2">
                        {lead.has_website && (
                          <Badge variant="outline" className="text-green-600 border-green-600">
                            ✓ Website
                          </Badge>
                        )}
                        {lead.has_social && (
                          <Badge variant="outline" className="text-blue-600 border-blue-600">
                            ✓ Social Media
                          </Badge>
                        )}
                        {lead.email && (
                          <Badge variant="outline">
                            ✓ Email
                          </Badge>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </>
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
}
