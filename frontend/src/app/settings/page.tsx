"use client";

import { useState } from "react";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { PageHeader } from "@/components/ui/PageHeader";
import { useAuth } from "@/lib/auth";
import { auth as authApi } from "@/lib/api";
import { useTheme } from "@/lib/theme";
import { Bell, Palette, Shield, Check, LogOut } from "lucide-react";
import { cn } from "@/lib/utils";
import toast from "react-hot-toast";

export default function SettingsPage() {
  const { logout } = useAuth();
  const { theme, setTheme } = useTheme();
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [changingPassword, setChangingPassword] = useState(false);

  const handleChangePassword = async () => {
    if (!currentPassword || !newPassword) {
      toast.error("Please fill in all password fields.");
      return;
    }
    if (newPassword !== confirmPassword) {
      toast.error("New passwords do not match.");
      return;
    }
    if (newPassword.length < 8) {
      toast.error("Password must be at least 8 characters.");
      return;
    }
    setChangingPassword(true);
    try {
      await authApi.changePassword({ current_password: currentPassword, new_password: newPassword });
      toast.success("Password updated!");
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    } catch (err: any) {
      toast.error(err?.detail || err?.message || "Failed to update password");
    } finally {
      setChangingPassword(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <PageHeader title="Settings" description="Change how DSir looks, how you sign in, and your session on this device." />

      <Card padding="md">
        <h2 className="flex items-center gap-2 font-display text-lg font-medium text-ink">
          <Palette className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" /> Appearance
        </h2>
        <p className="mt-1 text-sm text-ink-secondary">Choose a light or dark look, or follow your device.</p>
        <div className="mt-4 flex flex-wrap gap-2" role="group" aria-label="Color theme">
          {(["light", "dark", "system"] as const).map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => setTheme(t)}
              aria-pressed={theme === t}
              className={cn(
                "inline-flex items-center gap-1.5 rounded-full border px-4 py-2 text-sm font-medium capitalize transition-colors",
                theme === t
                  ? "border-coral-500 bg-coral-500/10 text-coral-700 dark:text-coral-400"
                  : "border-border text-ink-secondary hover:border-coral-300 hover:text-ink dark:hover:border-coral-500/40"
              )}
            >
              {theme === t && <Check className="h-3.5 w-3.5" aria-hidden="true" />}
              {t}
            </button>
          ))}
        </div>
      </Card>

      <Card padding="md">
        <h2 className="flex items-center gap-2 font-display text-lg font-medium text-ink">
          <Bell className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" /> Notifications
        </h2>
        <p className="mt-1 text-sm text-ink-secondary">Choose how you hear about course updates.</p>
        <div className="mt-3 space-y-1">
          {[
            { label: "Email notifications", desc: "Course updates and reminders" },
            { label: "Push notifications", desc: "Alerts in your browser" },
            { label: "Weekly digest", desc: "A short summary of your week" },
          ].map((item) => (
            <div key={item.label} className="flex items-center justify-between gap-4 border-b border-border py-3 last:border-b-0">
              <div>
                <p className="text-sm font-medium text-ink">{item.label}</p>
                <p className="text-xs text-ink-tertiary">{item.desc}</p>
              </div>
              <label className="relative inline-flex flex-shrink-0 cursor-pointer items-center">
                <input type="checkbox" className="peer sr-only" defaultChecked aria-label={item.label} />
                <span className="h-5 w-9 rounded-full bg-border transition-colors peer-checked:bg-coral-500 peer-focus-visible:ring-2 peer-focus-visible:ring-coral-500 peer-focus-visible:ring-offset-2 dark:bg-white/15 dark:peer-focus-visible:ring-offset-night-500" />
                <span className="pointer-events-none absolute left-0.5 top-0.5 h-4 w-4 rounded-full bg-white shadow-sm transition-transform peer-checked:translate-x-4" />
              </label>
            </div>
          ))}
        </div>
      </Card>

      <Card padding="md">
        <h2 className="flex items-center gap-2 font-display text-lg font-medium text-ink">
          <Shield className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" /> Password
        </h2>
        <p className="mt-1 text-sm text-ink-secondary">Use at least 8 characters.</p>
        <div className="mt-4 space-y-4">
          <Input label="Current Password" type="password" placeholder="Enter current password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} />
          <Input label="New Password" type="password" placeholder="Enter new password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
          <Input label="Confirm New Password" type="password" placeholder="Confirm new password" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} />
          <Button onClick={handleChangePassword} loading={changingPassword}>Update Password</Button>
        </div>
      </Card>

      <Card padding="md">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 font-display text-lg font-medium text-ink">
              <LogOut className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" /> Sign out
            </h2>
            <p className="mt-1 text-sm text-ink-secondary">Sign out of DSir on this device.</p>
          </div>
          <Button
            variant="danger"
            onClick={() => {
              logout();
              toast.success("Signed out");
            }}
          >
            Sign Out
          </Button>
        </div>
      </Card>
    </div>
  );
}
