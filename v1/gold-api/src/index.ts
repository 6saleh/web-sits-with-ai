import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import helmet from 'helmet';
import { runMigrations } from './config/setup';
import authRoutes from './routes/auth.routes';
import userRoutes from './routes/user.routes';
import adminRoutes from './routes/admin.routes';
//import { globalErrorHandler } from "./middlewares/globalErrorHandler";
import { globalErrorHandler } from "./middleware/error.middleware";
import productRoutes from "./routes/productRoutes";
import orderRoutes from "./routes/order.routes";




dotenv.config();

const app = express();

app.use(cors());
app.use(helmet());
app.use(express.json());

app.use("/api/auth", authRoutes);
app.use("/api/products", productRoutes);
app.use("/api/admin", adminRoutes);
app.use('/api/users', authRoutes);
app.use("/api/orders", orderRoutes);



app.get('/', (_req, res) => {
  res.send('Gold API is running 🟡');
});
app.use(globalErrorHandler);


// تجربة الاتصال وإجراء استعلام بسيط

import { pool } from './config/database';
import { QueryResult } from 'pg';

(async () => {
  try {
    const result: QueryResult = await pool.query('SELECT NOW()');
    console.log('✅ Connected to PostgreSQL - time is:', result.rows[0].now);
  } catch (err: unknown) {
    if (err instanceof Error) {
      console.error('❌ Error connecting to PostgreSQL:', err.message);
    } else {
      console.error('❌ Unknown error occurred during DB connection');
    }
  }
})();

// نشغّل المايغريشن لقاعده البيانات الداتا بيز
(async () => {
  await runMigrations();
})();


const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
  console.log(`🚀 Server running on port ${PORT}`);
});

