import { and, asc, eq, gte, ilike, isNull, lte, or, sql } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { inventoryMovements, products } from "@/db/schema";
import { canEditWorkspace, requireApiWorkspace } from "@/lib/api-auth";
import { createProductSchema } from "@/lib/product-schema";
import { isSameOriginRequest } from "@/lib/security";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });

  const search = request.nextUrl.searchParams.get("q")?.trim().slice(0, 100);
  const filter = request.nextUrl.searchParams.get("stock");
  const conditions = [eq(products.workspaceId, access.workspace.id), isNull(products.archivedAt)];
  if (search) conditions.push(or(ilike(products.name, `%${search}%`), ilike(products.sku, `%${search}%`), ilike(products.category, `%${search}%`))!);
  if (filter === "out") conditions.push(eq(products.quantity, 0));
  if (filter === "low") conditions.push(and(gte(products.quantity, 1), lte(products.quantity, products.lowStockThreshold))!);
  if (filter === "healthy") conditions.push(sql`${products.quantity} > ${products.lowStockThreshold}`);

  try {
    const items = await db.select().from(products).where(and(...conditions)).orderBy(asc(products.name)).limit(250);
    return NextResponse.json({ items, workspace: { id: access.workspace.id, name: access.workspace.name, currencyCode: access.workspace.currencyCode }, total: items.length });
  } catch (error) {
    console.error("product list query failed", error);
    return NextResponse.json({ error: "Inventory could not be loaded." }, { status: 500 });
  }
}

export async function POST(request: NextRequest) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  if (!canEditWorkspace(access.workspace.role)) return NextResponse.json({ error: "Your role cannot edit inventory." }, { status: 403 });

  let body: unknown;
  try { body = await request.json(); } catch { return NextResponse.json({ error: "The request body must be valid JSON." }, { status: 400 }); }
  const parsed = createProductSchema.safeParse(body);
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues[0]?.message ?? "Check the product details." }, { status: 400 });
  const value = parsed.data;

  try {
    const created = await db.transaction(async (tx) => {
      const [product] = await tx.insert(products).values({
        workspaceId: access.workspace.id,
        name: value.name,
        sku: value.sku ?? null,
        category: value.category || null,
        description: value.description || null,
        unitCost: value.unitCost == null ? null : Number(value.unitCost).toFixed(2),
        unitPrice: value.unitPrice == null ? null : Number(value.unitPrice).toFixed(2),
        quantity: value.quantity,
        lowStockThreshold: value.lowStockThreshold,
        trackInventory: value.trackInventory,
      }).returning();
      if (value.quantity > 0) {
        await tx.insert(inventoryMovements).values({
          workspaceId: access.workspace.id,
          productId: product.id,
          type: "received",
          quantityDelta: value.quantity,
          reason: "Initial stock",
          createdBy: access.user.id,
        });
      }
      return product;
    });
    return NextResponse.json({ item: created }, { status: 201 });
  } catch (error) {
    console.error("product create failed", error);
    const code = typeof error === "object" && error !== null && "code" in error ? error.code : null;
    if (code === "23505") return NextResponse.json({ error: "That SKU is already used in this workspace." }, { status: 409 });
    return NextResponse.json({ error: "Product could not be saved." }, { status: 500 });
  }
}
