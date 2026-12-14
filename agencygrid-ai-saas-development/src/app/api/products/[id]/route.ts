import { and, eq, isNull } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { products } from "@/db/schema";
import { canAdminWorkspace, canEditWorkspace, requireApiWorkspace } from "@/lib/api-auth";
import { updateProductSchema } from "@/lib/product-schema";
import { isSameOriginRequest, isValidUuid } from "@/lib/security";

export const dynamic = "force-dynamic";

type RouteContext = { params: Promise<{ id: string }> };

export async function PATCH(request: NextRequest, context: RouteContext) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  if (!canEditWorkspace(access.workspace.role)) return NextResponse.json({ error: "Your role cannot edit inventory." }, { status: 403 });
  const { id } = await context.params;
  if (!isValidUuid(id)) return NextResponse.json({ error: "Invalid product identifier." }, { status: 400 });

  let body: unknown;
  try { body = await request.json(); } catch { return NextResponse.json({ error: "The request body must be valid JSON." }, { status: 400 }); }
  const parsed = updateProductSchema.safeParse(body);
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues[0]?.message ?? "Check the product details." }, { status: 400 });
  const data = parsed.data;
  const update: Record<string, unknown> = { updatedAt: new Date() };
  if (data.name !== undefined) update.name = data.name;
  if (data.sku !== undefined) update.sku = data.sku;
  if (data.category !== undefined) update.category = data.category || null;
  if (data.description !== undefined) update.description = data.description || null;
  if (data.unitCost !== undefined) update.unitCost = data.unitCost == null ? null : Number(data.unitCost).toFixed(2);
  if (data.unitPrice !== undefined) update.unitPrice = data.unitPrice == null ? null : Number(data.unitPrice).toFixed(2);
  if (data.lowStockThreshold !== undefined) update.lowStockThreshold = data.lowStockThreshold;
  if (data.trackInventory !== undefined) update.trackInventory = data.trackInventory;

  try {
    const [item] = await db.update(products).set(update).where(and(
      eq(products.id, id), eq(products.workspaceId, access.workspace.id), isNull(products.archivedAt),
    )).returning();
    if (!item) return NextResponse.json({ error: "Product not found in this workspace." }, { status: 404 });
    return NextResponse.json({ item });
  } catch (error) {
    console.error("product update failed", error);
    const code = typeof error === "object" && error !== null && "code" in error ? error.code : null;
    if (code === "23505") return NextResponse.json({ error: "That SKU is already used in this workspace." }, { status: 409 });
    return NextResponse.json({ error: "Product could not be updated." }, { status: 500 });
  }
}

export async function DELETE(request: NextRequest, context: RouteContext) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  if (!canAdminWorkspace(access.workspace.role)) return NextResponse.json({ error: "An owner or administrator must archive products." }, { status: 403 });
  const { id } = await context.params;
  if (!isValidUuid(id)) return NextResponse.json({ error: "Invalid product identifier." }, { status: 400 });
  const [item] = await db.update(products).set({ archivedAt: new Date(), updatedAt: new Date() }).where(and(
    eq(products.id, id), eq(products.workspaceId, access.workspace.id), isNull(products.archivedAt),
  )).returning({ id: products.id });
  if (!item) return NextResponse.json({ error: "Product not found in this workspace." }, { status: 404 });
  return NextResponse.json({ ok: true });
}
