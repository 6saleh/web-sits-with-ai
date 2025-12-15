import { Request } from "express";

export const getTokenFromHeader = (req: Request): string | null => {
  const authHeader = req.headers['authorization'];
  console.log("🔍 Authorization Header:", authHeader);

  if (!authHeader || typeof authHeader !== "string" || !authHeader.toLowerCase().startsWith('bearer ')) {
    console.log("❌ لا يوجد توكن في الهيدر");
    return null;
  }

  const token = authHeader.split(' ')[1];
  console.log("✅ التوكن المستخرج:", token);
  return token;
};

