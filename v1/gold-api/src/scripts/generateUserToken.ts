// scripts/generateUserToken.ts
import jwt from "jsonwebtoken";
import dotenv from "dotenv";

dotenv.config();

const payload = {
  userId: 2,
  email: "user@example.com",
  role: "user", // 🔑 الدور العادي
};

const token = jwt.sign(payload, process.env.JWT_SECRET as string, {
  expiresIn: "7d",
});

console.log("🔐 User Token:");
console.log(token);

