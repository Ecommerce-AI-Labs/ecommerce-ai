export type IndividualPlan = {
  id: string;
  name: string;
  audience: "individual";
  price: null;
  interval: "month";
  priceStatus: "placeholder";
  description: string;
  features: string[];
  restrictions: string[];
  featured?: boolean;
};

export type AgencyPlan = {
  id: string;
  name: string;
  audience: "agency";
  salesOnly: true;
  price: null;
  priceStatus: "contact-sales";
  description: string;
  features: string[];
  restrictions: string[];
};

// Prices and quota limits remain centralized. No supplied price or entitlement is invented.
export const individualPlans: IndividualPlan[] = [
  {
    id: "starter",
    name: "Starter",
    audience: "individual",
    price: null,
    interval: "month",
    priceStatus: "placeholder",
    description: "A clear starting point for one commerce team.",
    features: ["Core workspace", "Product catalogue", "Inventory overview", "Essential reports"],
    restrictions: ["One business workspace", "Advanced analytics and AI are not included", "Usage limits to be confirmed"],
  },
  {
    id: "professional",
    name: "Professional",
    audience: "individual",
    price: null,
    interval: "month",
    priceStatus: "placeholder",
    description: "More depth for teams ready to optimize.",
    features: ["Everything in Starter", "Financial intelligence", "Advanced analytics", "AI insights when configured"],
    restrictions: ["One business workspace", "Usage limits to be confirmed"],
    featured: true,
  },
  {
    id: "business",
    name: "Business",
    audience: "individual",
    price: null,
    interval: "month",
    priceStatus: "placeholder",
    description: "More control for a growing operation.",
    features: ["Everything in Professional", "Forecasting and reporting", "Team roles", "Priority integration setup"],
    restrictions: ["Workspace and usage limits to be confirmed"],
  },
  {
    id: "enterprise",
    name: "Enterprise",
    audience: "individual",
    price: null,
    interval: "month",
    priceStatus: "placeholder",
    description: "A tailored deployment for complex teams.",
    features: ["Everything in Business", "Custom access controls", "Deployment planning", "Dedicated support options"],
    restrictions: ["Terms and entitlements set during contracting"],
  },
];

export const agencyPlans: AgencyPlan[] = [
  {
    id: "agency-starter",
    name: "Agency Starter",
    audience: "agency",
    salesOnly: true,
    price: null,
    priceStatus: "contact-sales",
    description: "A single operating view for a focused client portfolio.",
    features: ["Agency workspace", "Client workspaces", "Permission-aware client access", "Portfolio overview"],
    restrictions: ["Client and seat limits to be confirmed"],
  },
  {
    id: "agency-professional",
    name: "Agency Professional",
    audience: "agency",
    salesOnly: true,
    price: null,
    priceStatus: "contact-sales",
    description: "Bring more client performance into one workflow.",
    features: ["Everything in Agency Starter", "Portfolio comparisons", "Team assignment", "Client reporting"],
    restrictions: ["Client and seat limits to be confirmed"],
  },
  {
    id: "agency-enterprise",
    name: "Agency Enterprise",
    audience: "agency",
    salesOnly: true,
    price: null,
    priceStatus: "contact-sales",
    description: "Flexible controls for multi-team agencies.",
    features: ["Everything in Agency Professional", "Advanced permissions", "Custom onboarding", "Enterprise contracting"],
    restrictions: ["Terms set during contracting"],
  },
];

export const pricingDisclosure = "Pricing and usage limits are placeholders pending confirmed commercial terms. Agency plans are contact-sales only. Checkout is unavailable until Stripe test credentials and price IDs are configured.";
