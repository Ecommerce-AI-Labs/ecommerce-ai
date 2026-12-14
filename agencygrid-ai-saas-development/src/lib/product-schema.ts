import { z } from "zod";

const nullableMoney = z.union([
  z.number().finite().min(0),
  z.string().trim().regex(/^\d+(\.\d{1,2})?$/, "Enter a valid amount.").transform(Number),
]).nullable().optional();

const skuValue = z.string().trim().max(100).transform((value) => value ? value.toUpperCase() : null).nullable().optional();

export const createProductSchema = z.object({
  name: z.string().trim().min(1, "Product name is required.").max(160),
  sku: skuValue,
  category: z.string().trim().max(100).nullable().optional(),
  description: z.string().trim().max(2000).nullable().optional(),
  unitCost: nullableMoney,
  unitPrice: nullableMoney,
  quantity: z.number().int().min(0).max(2_000_000),
  lowStockThreshold: z.number().int().min(0).max(2_000_000).default(5),
  trackInventory: z.boolean().default(true),
});

export const updateProductSchema = createProductSchema.omit({ quantity: true }).partial().refine((data) => Object.keys(data).length > 0, "Provide at least one field to update.");

export const stockMovementSchema = z.object({
  quantityDelta: z.number().int().min(-2_000_000).max(2_000_000).refine((value) => value !== 0, "Enter a non-zero stock adjustment."),
  reason: z.string().trim().min(2, "Add a reason for this stock adjustment.").max(240),
});
