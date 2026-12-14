
import { redirect } from "next/navigation";
import { DashboardFrame } from "@/components/dashboard/dashboard-frame";
import { getVerifiedUser } from "@/lib/auth";

export const dynamic = "force-dynamic";

export default async function DashboardLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  const user = await getVerifiedUser();

  if (!user) {
    redirect("/signin?status=session-required");
  }

  return (
    <DashboardFrame>
      {children}
    </DashboardFrame>
  );
}
