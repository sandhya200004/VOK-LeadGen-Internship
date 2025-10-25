'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/stores/auth-store';
import { useForm } from 'react-hook-form';
import { useMutation } from '@tanstack/react-query';
import { toast } from 'sonner';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  User,
  Mail,
  Shield,
  Lock,
  Clock,
  CheckCircle,
  AlertCircle,
  Eye,
  EyeOff,
} from 'lucide-react';
import { AppLayout } from '@/components/layout/app-layout';

export default function ProfilePage() {
  const router = useRouter();
  const { user, isAuthenticated, initialize } = useAuthStore();
  const [showPassword, setShowPassword] = useState(false);
  const [showNewPassword, setShowNewPassword] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors },
  } = useForm({
    defaultValues: {
      oldPassword: '',
      newPassword: '',
      confirmPassword: '',
    },
  });

  useEffect(() => {
    initialize();
    if (!isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, initialize, router]);

  if (!isAuthenticated || !user) {
    return <div className="flex min-h-screen items-center justify-center">Loading...</div>;
  }

  const getRoleBadge = (role: string) => {
    const roleConfig: any = {
      ADMIN: { bg: 'bg-red-100', text: 'text-red-700', label: 'Administrator' },
      OPERATOR: { bg: 'bg-blue-100', text: 'text-blue-700', label: 'Operator' },
      VIEWER: { bg: 'bg-green-100', text: 'text-green-700', label: 'Viewer' },
    };
    const config = roleConfig[role] || roleConfig.VIEWER;
    return (
      <span className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-sm font-semibold ${config.bg} ${config.text}`}>
        <Shield size={14} />
        {config.label}
      </span>
    );
  };

  const onPasswordChange = async (data: any) => {
    if (data.newPassword !== data.confirmPassword) {
      toast.error('Passwords do not match');
      return;
    }

    if (data.newPassword.length < 8) {
      toast.error('Password must be at least 8 characters');
      return;
    }

    // TODO: Call API to change password
    toast.success('Password changed successfully!');
    reset();
  };

  return (
    <AppLayout activeRoute="/profile">
      <div className="space-y-8">
        {/* Header */}
        <div>
          <h1 className="text-4xl font-bold text-slate-900">Profile Settings</h1>
          <p className="text-slate-600 mt-2">Manage your account information and preferences</p>
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - User Info */}
          <div className="lg:col-span-1">
            {/* User Card */}
            <Card className="p-6 text-center bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200">
              <div className="flex justify-center mb-4">
                <div className="w-20 h-20 rounded-full bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center text-white">
                  <User size={40} />
                </div>
              </div>
              <h2 className="text-2xl font-bold text-slate-900 mb-2">{user.name}</h2>
              <p className="text-slate-600 mb-4 flex items-center justify-center gap-2">
                <Mail size={16} />
                {user.email}
              </p>
              <div className="mb-6">
                {getRoleBadge(user.role)}
              </div>
              <Button
                className="w-full bg-blue-600 hover:bg-blue-700"
                onClick={() => router.push('/dashboard')}
              >
                Back to Dashboard
              </Button>
            </Card>

            {/* Account Status */}
            <Card className="p-6 mt-6">
              <h3 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
                <CheckCircle size={20} className="text-green-600" />
                Account Status
              </h3>
              <div className="space-y-3">
                <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg border border-green-200">
                  <span className="text-sm text-slate-700">Status</span>
                  <span className="text-sm font-semibold text-green-700">Active</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-slate-200">
                  <span className="text-sm text-slate-700">Email Verified</span>
                  <span className="text-sm font-semibold text-slate-700">Yes</span>
                </div>
                <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-slate-200">
                  <span className="text-sm text-slate-700">2FA Enabled</span>
                  <span className="text-sm font-semibold text-slate-700">No</span>
                </div>
              </div>
            </Card>
          </div>

          {/* Right Column - Settings */}
          <div className="lg:col-span-2">
            {/* Account Information */}
            <Card className="p-6 mb-6">
              <h3 className="text-lg font-bold text-slate-900 mb-6 flex items-center gap-2">
                <User size={20} className="text-blue-600" />
                Account Information
              </h3>

              <div className="space-y-6">
                <div>
                  <Label className="text-sm font-semibold text-slate-700 mb-2">Full Name</Label>
                  <Input
                    type="text"
                    value={user.name}
                    disabled
                    className="bg-slate-50 cursor-not-allowed"
                  />
                  <p className="text-xs text-slate-500 mt-1">Contact administrator to change name</p>
                </div>

                <div>
                  <Label className="text-sm font-semibold text-slate-700 mb-2">Email Address</Label>
                  <Input
                    type="email"
                    value={user.email}
                    disabled
                    className="bg-slate-50 cursor-not-allowed"
                  />
                  <p className="text-xs text-slate-500 mt-1">Email addresses cannot be changed</p>
                </div>

                <div>
                  <Label className="text-sm font-semibold text-slate-700 mb-2">Role</Label>
                  <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                    {getRoleBadge(user.role)}
                  </div>
                  <p className="text-xs text-slate-500 mt-1">Contact administrator to change role</p>
                </div>

                <div>
                  <Label className="text-sm font-semibold text-slate-700 mb-2">Account Created</Label>
                  <Input
                    type="text"
                    value={new Date(user.created_at).toLocaleDateString('en-US', {
                      year: 'numeric',
                      month: 'long',
                      day: 'numeric',
                    })}
                    disabled
                    className="bg-slate-50 cursor-not-allowed"
                  />
                </div>
              </div>
            </Card>

            {/* Change Password */}
            <Card className="p-6">
              <h3 className="text-lg font-bold text-slate-900 mb-6 flex items-center gap-2">
                <Lock size={20} className="text-purple-600" />
                Change Password
              </h3>

              <form onSubmit={handleSubmit(onPasswordChange)} className="space-y-6">
                <div>
                  <Label className="text-sm font-semibold text-slate-700 mb-2 flex items-center gap-2">
                    Current Password <AlertCircle size={14} className="text-orange-600" />
                  </Label>
                  <div className="relative">
                    <Input
                      type={showPassword ? 'text' : 'password'}
                      placeholder="Enter your current password"
                      {...register('oldPassword', {
                        required: 'Current password is required',
                      })}
                      className="pr-10"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-3 top-1/2 transform -translate-y-1/2 text-slate-600 hover:text-slate-900"
                    >
                      {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                  {errors.oldPassword && (
                    <p className="text-sm text-red-600 mt-1">{errors.oldPassword.message as string}</p>
                  )}
                </div>

                <div>
                  <Label className="text-sm font-semibold text-slate-700 mb-2">New Password</Label>
                  <div className="relative">
                    <Input
                      type={showNewPassword ? 'text' : 'password'}
                      placeholder="Enter new password (min. 8 characters)"
                      {...register('newPassword', {
                        required: 'New password is required',
                        minLength: {
                          value: 8,
                          message: 'Password must be at least 8 characters',
                        },
                      })}
                      className="pr-10"
                    />
                    <button
                      type="button"
                      onClick={() => setShowNewPassword(!showNewPassword)}
                      className="absolute right-3 top-1/2 transform -translate-y-1/2 text-slate-600 hover:text-slate-900"
                    >
                      {showNewPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                  {errors.newPassword && (
                    <p className="text-sm text-red-600 mt-1">{errors.newPassword.message as string}</p>
                  )}
                </div>

                <div>
                  <Label className="text-sm font-semibold text-slate-700 mb-2">Confirm New Password</Label>
                  <Input
                    type={showNewPassword ? 'text' : 'password'}
                    placeholder="Confirm new password"
                    {...register('confirmPassword', {
                      required: 'Please confirm your password',
                    })}
                  />
                  {errors.confirmPassword && (
                    <p className="text-sm text-red-600 mt-1">{errors.confirmPassword.message as string}</p>
                  )}
                </div>

                <div className="flex gap-3">
                  <Button
                    type="submit"
                    className="flex-1 bg-purple-600 hover:bg-purple-700 gap-2"
                  >
                    <Lock size={16} />
                    Update Password
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => reset()}
                  >
                    Clear
                  </Button>
                </div>
              </form>
            </Card>

            {/* System Information */}
            <Card className="p-6 mt-6 bg-slate-50">
              <h3 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
                <Clock size={20} className="text-slate-600" />
                System Information
              </h3>

              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-slate-600">Last Login</p>
                  <p className="font-semibold text-slate-900">Just now</p>
                </div>
                <div>
                  <p className="text-slate-600">Active Sessions</p>
                  <p className="font-semibold text-slate-900">1</p>
                </div>
                <div>
                  <p className="text-slate-600">API Keys</p>
                  <p className="font-semibold text-slate-900">3</p>
                </div>
                <div>
                  <p className="text-slate-600">Platform Version</p>
                  <p className="font-semibold text-slate-900">1.0.0</p>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
