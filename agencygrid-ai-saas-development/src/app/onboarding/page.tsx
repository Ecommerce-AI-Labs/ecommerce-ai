
import { redirect } from "next/navigation";
import { getVerifiedUser } from "@/lib/auth";

export const dynamic = "force-dynamic";

export default async function OnboardingPage() {
  const user = await getVerifiedUser();

  if (!user) {
    redirect("/signin?status=session-required");
  }

  redirect("/dashboard");
}
