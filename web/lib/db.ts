import { neon } from "@neondatabase/serverless";

// Rolul din DATABASE_URL are doar drept de citire (SELECT).
export const sql = neon(process.env.DATABASE_URL!);
