import { z } from "zod";

export const settingsSchema = z.object({
  fullName: z.string().trim().min(2, "Enter a full name.").max(120),
  workspaceName: z.string().trim().min(2, "Enter a workspace name.").max(120),
  countryCode: z.string().trim().toUpperCase().length(2).optional().or(z.literal("")),
  currencyCode: z.string().trim().toUpperCase().length(3).optional().or(z.literal("")),
});
