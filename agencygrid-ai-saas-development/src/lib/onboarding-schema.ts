import { z } from "zod";

const optionalLabel = z
  .union([z.string().trim().max(100), z.null()])
  .transform((value) => value || null);

export const onboardingSchema = z.object({
  fullName: z.string().trim().min(2, "Enter your full name.").max(120),
  businessName: z.string().trim().min(2, "Enter a business name.").max(120),
  accountType: z.enum(["business", "agency"]),
  businessType: z.string().trim().min(1, "Choose a business type.").max(80),
  businessSize: z.enum(["solo", "2-10", "11-50", "51-200", "201+"]),
  goals: z.array(z.string().trim().min(1).max(80)).min(1, "Choose at least one objective.").max(8),
  ecommercePlatform: optionalLabel,
  countryCode: z.string().trim().toUpperCase().length(2).optional().or(z.literal("")),
  currencyCode: z.string().trim().toUpperCase().length(3).optional().or(z.literal("")),
});

export type OnboardingInput = z.infer<typeof onboardingSchema>;
