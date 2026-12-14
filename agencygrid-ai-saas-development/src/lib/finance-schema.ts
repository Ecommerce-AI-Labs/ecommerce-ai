import { z } from "zod";

export const createFinancialTransactionSchema = z.object({
  type: z.enum(["revenue", "expense"]),
  category: z.string().trim().min(1, "Choose a category.").max(100),
  description: z.string().trim().max(500).nullable().optional(),
  amount: z.number().finite().positive("Amount must be greater than zero.").max(1_000_000_000),
  occurredAt: z.string().datetime({ offset: true }),
});
