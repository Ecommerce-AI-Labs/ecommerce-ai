import { z } from "zod";

export const contactSchema = z.object({
  name: z.string().trim().min(2, "Enter your name.").max(120),
  email: z.string().trim().email("Enter a valid email address.").max(254),
  company: z.string().trim().max(140).optional(),
  message: z.string().trim().min(20, "Add a little more detail (at least 20 characters).").max(3000),
  website: z.string().max(0).optional(),
});
