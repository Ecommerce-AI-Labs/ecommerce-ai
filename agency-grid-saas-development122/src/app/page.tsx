import { LandingPage } from "@/components/marketing/landing-page";
import { getPlanCatalog } from "@/lib/data/server";
import { createClient } from "@/lib/supabase/server";

export default async function HomePage() {
  const [plans, supabase] = await Promise.all([getPlanCatalog(), createClient()]);
  let signedIn = false;
  if (supabase) {
    const { data: { user } } = await supabase.auth.getUser();
    signedIn = Boolean(user);
  }
  return <LandingPage plans={plans} signedIn={signedIn} />;
}
