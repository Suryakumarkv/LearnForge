import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Job Tracker — Career Pipeline & Interview OS",
  description:
    "Separate job application management, interview scheduling, company-specific preparation, and search analytics.",
};

export default function JobTrackerLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
