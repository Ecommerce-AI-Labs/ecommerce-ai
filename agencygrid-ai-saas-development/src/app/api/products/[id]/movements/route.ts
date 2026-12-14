import { and, desc, eq, isNull, sql } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { inventoryMovements, products } from "@/db/schema";
import { canEditWorkspace, requireApiWorkspace } from "@/lib/api-auth";
import { stockMovementSchema } from "@/lib/product-schema";
import { isSameOriginRequest, isValidUuid } from "@/lib/security";

export const dynamic = "force-dynamic";

type RouteContext = { params: Promise<{ id: string }> };

export async function GET(request: NextRequest, context: RouteContext) {
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  const { id } = await context.params;
  if (!isValidUuid(id)) return NextResponse.json({ error: "Invalid product identifier." }, { status: 400 });

  const [product] = await db.select({ id: products.id, name: products.name, quantity: products.quantity })
    .from(products).where(and(eq(products.id, id), eq(products.workspaceId, access.workspace.id), isNull(products.archivedAt))).limit(1);
  if (!product) return NextResponse.json({ error: "Product not found in this workspace." }, { status: 404 });

  const movements = await db.select({ id: inventoryMovements.id, type: inventoryMovements.type, quantityDelta: inventoryMovements.quantityDelta, reason: inventoryMovements.reason, createdAt: inventoryMovements.createdAt })
    .from(inventoryMovements).where(and(eq(inventoryMovements.productId, id), eq(inventoryMovements.workspaceId, access.workspace.id)))
    .orderBy(desc(inventoryMovements.createdAt)).limit(50);
  return NextResponse.json({ product, movements });
}

export async function POST(request: NextRequest, context: RouteContext) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  if (!canEditWorkspace(access.workspace.role)) return NextResponse.json({ error: "Your role cannot adjust inventory." }, { status: 403 });
  const { id } = await context.params;
  if (!isValidUuid(id)) return NextResponse.json({ error: "Invalid product identifier." }, { status: 400 });

  let body: unknown;
  try { body = await request.json(); } catch { return NextResponse.json({ error: "The request body must be valid JSON." }, { status: 400 }); }
  const parsed = stockMovementSchema.safeParse(body);
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues[0]?.message ?? "Check the stock adjustment." }, { status: 400 });

  try {
    const movement = await db.transaction(async (tx) => {
      const [updated] = await tx.update(products).set({
        quantity: sql`${products.quantity} + ${parsed.data.quantityDelta}`,
        updatedAt: new Date(),
      }).where(and(
        eq(products.id, id),
        eq(products.workspaceId, access.workspace.id),
        isNull(products.archivedAt),
        sql`${products.quantity} + ${parsed.data.quantityDelta} >= 0`,
      )).returning({ id: products.id, quantity: products.quantity });
      if (!updated) return null;
      const [record] = await tx.insert(inventoryMovements).values({
        workspaceId: access.workspace.id,
        productId: id,
        type: parsed.data.quantityDelta > 0 ? "received" : "adjustment",
        quantityDelta: parsed.data.quantityDelta,
        reason: parsed.data.reason,
        createdBy: access.user.id,
      }).returning();
      return { record, product: updated };
    });

    if (!movement) return NextResponse.json({ error: "Product not found or stock cannot be reduced below zero." }, { status: 409 });
    return NextResponse.json(movement, { status: 201 });
  } catch (error) {
    console.error("inventory movement failed", error);
    return NextResponse.json({ error: "Stock adjustment could not be saved." }, { status: 500 });
  }
}
