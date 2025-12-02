'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/stores/auth-store';
import { Button } from '@/components/ui/button';
import { Avatar } from '@/components/ui/avatar';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import {
  LayoutDashboard,
  Users,
  Mail,
  BarChart3,
  Settings,
  Menu,
  X,
  LogOut,
  User,
  Bell,
  Target,
  FileText,
} from 'lucide-react';
import Link from 'next/link';
import Image from 'next/image';

interface AppLayoutProps {
  children: React.ReactNode;
  activeRoute?: string;
}

export function AppLayout({ children, activeRoute }: AppLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isChecking, setIsChecking] = useState(true);
  const router = useRouter();
  const { user, logout, isAuthenticated, initialize } = useAuthStore();

  useEffect(() => {
    // Initialize auth state on mount
    initialize();
  }, [initialize]);

  useEffect(() => {
    // Only redirect if not authenticated and initialization is complete
    if (isChecking && !isAuthenticated) {
      const timer = setTimeout(() => {
        setIsChecking(false);
        if (!isAuthenticated) {
          router.replace('/login'); // Use replace to avoid history pollution
        }
      }, 500); // Small delay to allow hydration
      
      return () => clearTimeout(timer);
    } else if (isAuthenticated) {
      setIsChecking(false);
    }
  }, [isAuthenticated, isChecking, router]);

  // Prevent back button from logging out
  useEffect(() => {
    const handlePopState = (e: PopStateEvent) => {
      if (isAuthenticated) {
        // User is authenticated, prevent logout on back navigation
        e.preventDefault();
      }
    };

    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, [isAuthenticated]);

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  // Show loading state while checking auth
  if (isChecking || !isAuthenticated) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading...</p>
        </div>
      </div>
    );
  }

  const navigationItems = [
    {
      label: 'Dashboard',
      icon: LayoutDashboard,
      href: '/dashboard',
      color: 'text-blue-500',
    },
    {
      label: 'Leads',
      icon: Users,
      href: '/leads',
      color: 'text-green-500',
    },
    {
      label: 'ICP Config',
      icon: Target,
      href: '/icp',
      color: 'text-pink-500',
    },
    {
      label: 'Enrichment',
      icon: Mail,
      href: '/enrichment',
      color: 'text-purple-500',
    },
    {
      label: 'Scraping',
      icon: BarChart3,
      href: '/scraping',
      color: 'text-orange-500',
    },
    {
      label: 'Reports',
      icon: FileText,
      href: '/reports',
      color: 'text-cyan-500',
    },
  ];

  return (
    <div className="flex h-screen overflow-hidden bg-gradient-to-br from-slate-50 via-slate-50 to-slate-100">
      {/* Sidebar */}
      <div
        className={`fixed inset-y-0 left-0 z-40 w-64 transform bg-white shadow-xl transition-transform duration-300 ease-in-out ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        } md:relative md:translate-x-0`}
      >
        {/* Sidebar Header */}
        <div className="flex h-20 items-center justify-between border-b border-slate-200 px-6">
          <div className="flex items-center gap-3">
            <Image 
              src="/triverse-logo.svg" 
              alt="Triverse Solutions" 
              width={180}
              height={45}
              priority
              className="object-contain"
            />
          </div>
          <button
            onClick={() => setSidebarOpen(false)}
            className="text-gray-500 hover:text-gray-700 md:hidden"
          >
            <X size={20} />
          </button>
        </div>

        {/* Sidebar Navigation */}
        <nav className="flex-1 space-y-2 overflow-y-auto px-4 py-6">
          {navigationItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeRoute === item.href;
            return (
              <Link key={item.href} href={item.href}>
                <button
                  onClick={() => setMobileMenuOpen(false)}
                  className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200 group ${
                    isActive
                      ? 'bg-gradient-to-r from-blue-50 to-blue-100 border-l-4 border-blue-500'
                      : 'hover:bg-slate-50 text-slate-700'
                  }`}
                >
                  <Icon
                    size={20}
                    className={`transition-colors ${
                      isActive ? 'text-blue-600' : `${item.color} group-hover:opacity-80`
                    }`}
                  />
                  <span
                    className={`font-medium transition-colors ${
                      isActive ? 'text-blue-700' : 'text-slate-700'
                    }`}
                  >
                    {item.label}
                  </span>
                  {isActive && (
                    <div className="ml-auto h-2 w-2 rounded-full bg-blue-600" />
                  )}
                </button>
              </Link>
            );
          })}
        </nav>

        {/* Sidebar Footer */}
        <div className="border-t border-slate-200 px-4 py-6">
          <div className="rounded-lg bg-gradient-to-br from-blue-50 to-blue-100 p-4">
            <h3 className="font-semibold text-slate-800">Pro Tip</h3>
            <p className="text-sm text-slate-600 mt-1">
              Use keyboard shortcuts to navigate faster
            </p>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Top Navbar */}
        <div className="flex h-20 items-center justify-between border-b border-slate-200 bg-white shadow-sm px-6">
          {/* Left side: Menu Toggle */}
          <div className="flex items-center gap-4">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="text-slate-600 hover:text-slate-900 md:hidden"
            >
              <Menu size={24} />
            </button>
            <div className="hidden md:block">
              <Image 
                src="/triverse-logo.svg" 
                alt="Triverse Solutions" 
                width={160}
                height={40}
                priority
                className="object-contain"
              />
            </div>
          </div>

          {/* Right side: Notifications & User Menu */}
          <div className="flex items-center gap-4">
            {/* Notifications */}
            <button className="relative p-2 text-slate-600 hover:bg-slate-100 rounded-lg transition-colors">
              <Bell size={20} />
              <span className="absolute top-1 right-1 h-2 w-2 bg-red-500 rounded-full animate-pulse" />
            </button>

            {/* User Menu */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <button className="flex items-center gap-3 px-3 py-2 rounded-lg hover:bg-slate-100 transition-colors">
                  <Avatar className="h-9 w-9 bg-gradient-to-br from-blue-500 to-blue-700">
                    <span className="text-white font-bold">
                      {user?.email?.[0]?.toUpperCase()}
                    </span>
                  </Avatar>
                  <div className="hidden sm:block">
                    <p className="text-sm font-medium text-slate-700">
                      {user?.name || 'User'}
                    </p>
                    <p className="text-xs text-slate-500">{user?.role}</p>
                  </div>
                </button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuItem 
                  className="cursor-pointer"
                  onClick={() => router.push('/profile')}
                >
                  <User size={16} className="mr-2" />
                  <span>Profile & Settings</span>
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem className="cursor-pointer text-red-600">
                  <LogOut size={16} className="mr-2" />
                  <span onClick={handleLogout}>Logout</span>
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>

        {/* Page Content */}
        <div className="flex-1 overflow-y-auto">
          <div className="p-6 md:p-8">{children}</div>
        </div>
      </div>

      {/* Mobile Overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-black bg-opacity-50 md:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}
    </div>
  );
}
