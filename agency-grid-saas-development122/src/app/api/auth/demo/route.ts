import { NextResponse } from "next/server";

export async function POST() {
  const response = NextResponse.json({ ok: true, mode: "demo" });
  response.cookies.set("agency_grid_demo", "1", {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production",
    path: "/",
    maxAge: 60 * 60 * 24 * 7,
  });
  return response;
}

export async function DELETE() {
  const response = NextResponse.json({ ok: true });
  response.cookies.set("agency_grid_demo", "", { path: "/", maxAge: 0 });
  return response;
}
