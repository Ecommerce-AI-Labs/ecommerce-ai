import {
  boolean,
  check,
  index,
  integer,
  jsonb,
  numeric,
  pgEnum,
  pgTable,
  primaryKey,
  text,
  timestamp,
  uniqueIndex,
  uuid,
  varchar,
} from "drizzle-orm/pg-core";
import { sql } from "drizzle-orm";

export const accountTypeEnum = pgEnum("account_type", ["business", "agency", "platform_admin"]);
export const workspaceTypeEnum = pgEnum("workspace_type", ["business", "agency"]);
export const membershipRoleEnum = pgEnum("membership_role", ["owner", "admin", "analyst", "member", "client"]);
export const membershipStatusEnum = pgEnum("membership_status", ["active", "invited", "suspended"]);
export const inventoryMovementTypeEnum = pgEnum("inventory_movement_type", ["received", "sold", "adjustment", "return", "damaged"]);
export const transactionTypeEnum = pgEnum("transaction_type", ["revenue", "expense"]);
export const integrationStatusEnum = pgEnum("integration_status", ["pending", "connected", "error", "disconnected"]);

const createdAt = () => timestamp("created_at", { withTimezone: true }).notNull().defaultNow();
const updatedAt = () => timestamp("updated_at", { withTimezone: true }).notNull().defaultNow();

export const profiles = pgTable("profiles", {
  id: uuid("id").primaryKey(),
  email: text("email").notNull().unique(),
  fullName: text("full_name").notNull(),
  accountType: accountTypeEnum("account_type").notNull().default("business"),
  countryCode: varchar("country_code", { length: 2 }),
  currencyCode: varchar("currency_code", { length: 3 }),
  onboardingCompleted: boolean("onboarding_completed").notNull().default(false),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
});

export const workspaces = pgTable("workspaces", {
  id: uuid("id").primaryKey().defaultRandom(),
  ownerId: uuid("owner_id").notNull().references(() => profiles.id, { onDelete: "restrict" }),
  name: text("name").notNull(),
  slug: varchar("slug", { length: 80 }).notNull().unique(),
  type: workspaceTypeEnum("type").notNull().default("business"),
  businessType: text("business_type"),
  businessSize: text("business_size"),
  ecommercePlatform: text("ecommerce_platform"),
  countryCode: varchar("country_code", { length: 2 }),
  currencyCode: varchar("currency_code", { length: 3 }),
  goals: jsonb("goals").$type<string[]>().notNull().default(sql`'[]'::jsonb`),
  archivedAt: timestamp("archived_at", { withTimezone: true }),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [index("workspaces_owner_idx").on(table.ownerId)]);

export const workspaceMembers = pgTable("workspace_members", {
  workspaceId: uuid("workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  profileId: uuid("profile_id").notNull().references(() => profiles.id, { onDelete: "cascade" }),
  role: membershipRoleEnum("role").notNull().default("member"),
  status: membershipStatusEnum("status").notNull().default("active"),
  permissions: jsonb("permissions").$type<Record<string, boolean>>().notNull().default(sql`'{}'::jsonb`),
  invitedBy: uuid("invited_by").references(() => profiles.id, { onDelete: "set null" }),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [
  primaryKey({ columns: [table.workspaceId, table.profileId] }),
  index("workspace_members_profile_idx").on(table.profileId, table.status),
]);

export const agencyClients = pgTable("agency_clients", {
  id: uuid("id").primaryKey().defaultRandom(),
  agencyWorkspaceId: uuid("agency_workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  clientWorkspaceId: uuid("client_workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  assignedBy: uuid("assigned_by").references(() => profiles.id, { onDelete: "set null" }),
  archivedAt: timestamp("archived_at", { withTimezone: true }),
  createdAt: createdAt(),
}, (table) => [
  uniqueIndex("agency_clients_pair_unique").on(table.agencyWorkspaceId, table.clientWorkspaceId),
  index("agency_clients_client_idx").on(table.clientWorkspaceId),
  check("agency_clients_not_self_check", sql`${table.agencyWorkspaceId} <> ${table.clientWorkspaceId}`),
]);

export const products = pgTable("products", {
  id: uuid("id").primaryKey().defaultRandom(),
  workspaceId: uuid("workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  name: text("name").notNull(),
  sku: varchar("sku", { length: 100 }),
  category: text("category"),
  description: text("description"),
  unitCost: numeric("unit_cost", { precision: 14, scale: 2 }),
  unitPrice: numeric("unit_price", { precision: 14, scale: 2 }),
  quantity: integer("quantity").notNull().default(0),
  lowStockThreshold: integer("low_stock_threshold").notNull().default(5),
  trackInventory: boolean("track_inventory").notNull().default(true),
  archivedAt: timestamp("archived_at", { withTimezone: true }),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [
  uniqueIndex("products_workspace_sku_unique").on(table.workspaceId, table.sku),
  index("products_workspace_name_idx").on(table.workspaceId, table.name),
  index("products_stock_alert_idx").on(table.workspaceId, table.quantity, table.lowStockThreshold),
  check("products_quantity_nonnegative_check", sql`${table.quantity} >= 0`),
  check("products_low_stock_nonnegative_check", sql`${table.lowStockThreshold} >= 0`),
  check("products_unit_cost_nonnegative_check", sql`${table.unitCost} is null or ${table.unitCost} >= 0`),
  check("products_unit_price_nonnegative_check", sql`${table.unitPrice} is null or ${table.unitPrice} >= 0`),
]);

export const inventoryMovements = pgTable("inventory_movements", {
  id: uuid("id").primaryKey().defaultRandom(),
  workspaceId: uuid("workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  productId: uuid("product_id").notNull().references(() => products.id, { onDelete: "cascade" }),
  type: inventoryMovementTypeEnum("type").notNull(),
  quantityDelta: integer("quantity_delta").notNull(),
  reason: text("reason"),
  createdBy: uuid("created_by").references(() => profiles.id, { onDelete: "set null" }),
  createdAt: createdAt(),
}, (table) => [
  index("inventory_movements_workspace_created_idx").on(table.workspaceId, table.createdAt),
  index("inventory_movements_product_created_idx").on(table.productId, table.createdAt),
  check("inventory_movements_nonzero_check", sql`${table.quantityDelta} <> 0`),
]);

export const orders = pgTable("orders", {
  id: uuid("id").primaryKey().defaultRandom(),
  workspaceId: uuid("workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  externalId: text("external_id"),
  currencyCode: varchar("currency_code", { length: 3 }).notNull(),
  status: text("status").notNull().default("completed"),
  subtotal: numeric("subtotal", { precision: 14, scale: 2 }).notNull(),
  discount: numeric("discount", { precision: 14, scale: 2 }).notNull().default("0"),
  tax: numeric("tax", { precision: 14, scale: 2 }).notNull().default("0"),
  total: numeric("total", { precision: 14, scale: 2 }).notNull(),
  source: text("source").notNull().default("manual"),
  isEstimate: boolean("is_estimate").notNull().default(false),
  orderedAt: timestamp("ordered_at", { withTimezone: true }).notNull(),
  createdAt: createdAt(),
}, (table) => [
  uniqueIndex("orders_workspace_external_unique").on(table.workspaceId, table.externalId),
  index("orders_workspace_ordered_idx").on(table.workspaceId, table.orderedAt),
  check("orders_amounts_nonnegative_check", sql`${table.subtotal} >= 0 and ${table.discount} >= 0 and ${table.tax} >= 0 and ${table.total} >= 0`),
]);

export const orderItems = pgTable("order_items", {
  id: uuid("id").primaryKey().defaultRandom(),
  orderId: uuid("order_id").notNull().references(() => orders.id, { onDelete: "cascade" }),
  productId: uuid("product_id").references(() => products.id, { onDelete: "set null" }),
  productName: text("product_name").notNull(),
  sku: varchar("sku", { length: 100 }),
  quantity: integer("quantity").notNull(),
  unitPrice: numeric("unit_price", { precision: 14, scale: 2 }).notNull(),
  createdAt: createdAt(),
}, (table) => [
  index("order_items_order_idx").on(table.orderId),
  check("order_items_positive_quantity_check", sql`${table.quantity} > 0`),
  check("order_items_unit_price_nonnegative_check", sql`${table.unitPrice} >= 0`),
]);

export const financialTransactions = pgTable("financial_transactions", {
  id: uuid("id").primaryKey().defaultRandom(),
  workspaceId: uuid("workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  type: transactionTypeEnum("type").notNull(),
  category: text("category").notNull(),
  description: text("description"),
  amount: numeric("amount", { precision: 14, scale: 2 }).notNull(),
  currencyCode: varchar("currency_code", { length: 3 }).notNull(),
  isEstimate: boolean("is_estimate").notNull().default(false),
  source: text("source").notNull().default("manual"),
  occurredAt: timestamp("occurred_at", { withTimezone: true }).notNull(),
  createdAt: createdAt(),
}, (table) => [
  index("financial_transactions_workspace_date_idx").on(table.workspaceId, table.occurredAt),
  index("financial_transactions_workspace_type_idx").on(table.workspaceId, table.type),
  check("financial_transactions_amount_nonnegative_check", sql`${table.amount} >= 0`),
]);

export const integrationConnections = pgTable("integration_connections", {
  id: uuid("id").primaryKey().defaultRandom(),
  workspaceId: uuid("workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  provider: text("provider").notNull(),
  status: integrationStatusEnum("status").notNull().default("pending"),
  accountLabel: text("account_label"),
  connectedAt: timestamp("connected_at", { withTimezone: true }),
  lastSyncAt: timestamp("last_sync_at", { withTimezone: true }),
  lastError: text("last_error"),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [
  uniqueIndex("integration_connections_workspace_provider_unique").on(table.workspaceId, table.provider),
  index("integration_connections_workspace_idx").on(table.workspaceId),
]);

export const conversations = pgTable("ai_conversations", {
  id: uuid("id").primaryKey().defaultRandom(),
  workspaceId: uuid("workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }),
  createdBy: uuid("created_by").notNull().references(() => profiles.id, { onDelete: "cascade" }),
  title: text("title").notNull().default("New conversation"),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [index("ai_conversations_workspace_created_idx").on(table.workspaceId, table.createdAt)]);

export const conversationMessages = pgTable("ai_messages", {
  id: uuid("id").primaryKey().defaultRandom(),
  conversationId: uuid("conversation_id").notNull().references(() => conversations.id, { onDelete: "cascade" }),
  role: text("role").notNull(),
  content: text("content").notNull(),
  createdAt: createdAt(),
}, (table) => [
  index("ai_messages_conversation_created_idx").on(table.conversationId, table.createdAt),
  check("ai_messages_role_check", sql`${table.role} in ('user', 'assistant')`),
]);

export const notifications = pgTable("notifications", {
  id: uuid("id").primaryKey().defaultRandom(),
  profileId: uuid("profile_id").notNull().references(() => profiles.id, { onDelete: "cascade" }),
  workspaceId: uuid("workspace_id").references(() => workspaces.id, { onDelete: "cascade" }),
  title: text("title").notNull(),
  body: text("body").notNull(),
  readAt: timestamp("read_at", { withTimezone: true }),
  createdAt: createdAt(),
}, (table) => [index("notifications_profile_created_idx").on(table.profileId, table.createdAt)]);

export const contactInquiries = pgTable("contact_inquiries", {
  id: uuid("id").primaryKey().defaultRandom(),
  name: text("name").notNull(),
  email: text("email").notNull(),
  company: text("company"),
  message: text("message").notNull(),
  status: text("status").notNull().default("new"),
  createdAt: createdAt(),
}, (table) => [index("contact_inquiries_created_idx").on(table.createdAt)]);

export const subscriptions = pgTable("subscriptions", {
  id: uuid("id").primaryKey().defaultRandom(),
  workspaceId: uuid("workspace_id").notNull().references(() => workspaces.id, { onDelete: "cascade" }).unique(),
  providerCustomerId: text("provider_customer_id"),
  providerSubscriptionId: text("provider_subscription_id").unique(),
  planId: text("plan_id"),
  status: text("status").notNull().default("unconfigured"),
  currentPeriodEnd: timestamp("current_period_end", { withTimezone: true }),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
}, (table) => [index("subscriptions_status_idx").on(table.status)]);
