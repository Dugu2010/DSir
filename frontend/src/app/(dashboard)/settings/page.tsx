'use client';

import * as React from 'react';
import Link from 'next/link';
import { User, Settings as SettingsIcon, Shield, Trash2, LogOut, Mail } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

export default function SettingsPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-lg font-semibold text-foreground">Settings</h1>
          <p className="text-body-md text-muted-foreground mt-1">
            Manage your account and preferences
          </p>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <Card className="col-span-2 md:col-span-1">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <User className="h-5 w-5" />
              Profile
            </CardTitle>
            <CardDescription>Update your personal information</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-4">
              <div className="h-12 w-12 rounded-full bg-muted">
                <span className="text-body-sm font-medium">U</span>
              </div>
              <div>
                <p className="text-body-sm font-medium text-foreground">Student</p>
                <p className="text-caption text-muted-foreground">Class 11 Commerce</p>
              </div>
            </div>
            <Button variant="outline" className="w-full" asChild>
              <Link href="/settings/profile">Edit profile</Link>
            </Button>
          </CardContent>
        </Card>

        <Card className="col-span-2 md:col-span-1">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <SettingsIcon className="h-5 w-5" />
              Preferences
            </CardTitle>
            <CardDescription>Theme, language, and study settings</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-body-sm text-muted-foreground">
              Customise your learning experience including theme, notifications, and study goals.
            </p>
            <Button variant="outline" className="w-full" asChild>
              <Link href="/settings/preferences">Configure preferences</Link>
            </Button>
          </CardContent>
        </Card>

        <Card className="col-span-2 md:col-span-1">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5" />
              Security
            </CardTitle>
            <CardDescription>Password and account security settings</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-body-sm text-muted-foreground">
              Manage your password and active sessions.
            </p>
            <Button variant="outline" className="w-full">Change password</Button>
          </CardContent>
        </Card>

        <Card className="col-span-2 md:col-span-1">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Mail className="h-5 w-5" />
              Privacy
            </CardTitle>
            <CardDescription>Data management and deletion</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-body-sm text-muted-foreground">
              View our privacy policy and manage your data.
            </p>
            <Button variant="outline" className="w-full" asChild>
              <Link href="/privacy">View privacy policy</Link>
            </Button>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Trash2 className="h-5 w-5 text-destructive" />
            Delete Account
          </CardTitle>
          <CardDescription className="text-destructive">
            Permanently delete your account and all associated data. This cannot be undone.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-body-sm text-muted-foreground mb-4">
            Deleting your account will remove all your learning progress, examination results,
            mistake records, and personal data. This action is irreversible.
          </p>
          <Button variant="destructive" className="w-full">
            Delete account
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
