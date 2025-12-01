import React from "react";
import { cn } from "@/lib/utils";
import { AlertCircle, CheckCircle2 } from "lucide-react";

export interface AlertProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: "default" | "destructive";
  children: React.ReactNode;
}

export function Alert({ variant = "default", className, children, ...props }: AlertProps) {
  return (
    <div
      className={cn(
        "relative w-full rounded-lg border px-4 py-3 text-sm flex items-center gap-3",
        variant === "destructive"
          ? "border-destructive bg-destructive/10 text-destructive"
          : "border-border bg-muted text-foreground",
        className
      )}
      {...props}
    >
      {variant === "destructive" ? (
        <AlertCircle className="h-5 w-5 text-destructive" />
      ) : (
        <CheckCircle2 className="h-5 w-5 text-green-600" />
      )}
      <div className="flex-1">{children}</div>
    </div>
  );
}

export function AlertDescription({ children }: { children: React.ReactNode }) {
  return <div className="mt-1 text-sm leading-relaxed">{children}</div>;
}
