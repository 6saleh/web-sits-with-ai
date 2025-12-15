// src/controllers/order.controller.ts

import { Request, Response } from "express";
import { pool } from "../config/database";
import { AuthenticatedRequest } from "../middleware/auth.middleware";

export const getAllOrders = async (req: AuthenticatedRequest, res: Response) => {
  try {
    // جلب كل الطلبات
    const ordersQuery = `
      SELECT 
        o.id AS order_id,
        o.user_id,
        u.name AS user_name,
        o.status,
        o.created_at,
        oi.product_id,
        p.name AS product_name,
        p.price,
        oi.quantity,
        oi.unit_price
      FROM orders o
      JOIN users u ON o.user_id = u.id
      JOIN order_items oi ON o.id = oi.order_id
      JOIN products p ON oi.product_id = p.id
      ORDER BY o.created_at DESC
    `;

    const { rows } = await pool.query(ordersQuery);

    // إعادة ترتيب البيانات حسب الطلب
    const ordersMap: { [key: string]: any } = {};

    for (const row of rows) {
      const orderId = row.order_id;

      if (!ordersMap[orderId]) {
        ordersMap[orderId] = {
          order_id: orderId,
          user_id: row.user_id,
          user_name: row.user_name,
          status: row.status,
          created_at: row.created_at,
          items: [],
        };
      }

      ordersMap[orderId].items.push({
        product_id: row.product_id,
        product_name: row.product_name,
        quantity: row.quantity,
        unit_price: row.unit_price,
      });
    }

    const formattedOrders = Object.values(ordersMap);

    res.status(200).json({
      success: true,
      orders: formattedOrders,
    });
  } catch (error) {
    console.error("Error fetching orders:", error);
    res.status(500).json({ success: false, message: "حدث خطأ أثناء جلب الطلبات." });
  }
};

// src/controllers/order.controller.ts

export const getMyOrders = async (req: AuthenticatedRequest, res: Response) => {
  try {
    const userId = req.user?.id;

    const query = `
      SELECT 
        o.id AS order_id,
        o.status,
        o.created_at,
        oi.product_id,
        p.name AS product_name,
        p.price,
        oi.quantity,
        oi.unit_price
      FROM orders o
      JOIN order_items oi ON o.id = oi.order_id
      JOIN products p ON oi.product_id = p.id
      WHERE o.user_id = $1
      ORDER BY o.created_at DESC
    `;

    const { rows } = await pool.query(query, [userId]);

    // ترتيب النتائج حسب الطلب
    const ordersMap: { [key: string]: any } = {};

    for (const row of rows) {
      const orderId = row.order_id;

      if (!ordersMap[orderId]) {
        ordersMap[orderId] = {
          order_id: orderId,
          status: row.status,
          created_at: row.created_at,
          items: [],
        };
      }

      ordersMap[orderId].items.push({
        product_id: row.product_id,
        product_name: row.product_name,
        quantity: row.quantity,
        unit_price: row.unit_price,
      });
    }
    console.log("✅ GET /orders/my route reached");

    const myOrders = Object.values(ordersMap);

    res.status(200).json({
      success: true,
      orders: myOrders,
    });
  } catch (error) {
    console.error("Error fetching my orders:", error);
    res.status(500).json({ success: false, message: "حدث خطأ أثناء جلب طلباتك." });
  }
};

export const createOrder = async (req: AuthenticatedRequest, res: Response) => {
  try {
    console.log("🟢 دخل إلى createOrder");

    // 🛡️ تحقق من هوية المستخدم
    if (!req.user || !req.user.id) {
      return res.status(401).json({
        success: false,
        message: "المستخدم غير مصرح له. لا يمكن إنشاء الطلب.",
      });
    }

    const userId = req.user.id;
    console.log("✅ userId:", userId);        // بعد استخراج userId
    const { items } = req.body;
    console.log("🛒 items:", items);          // بعد استخراج المنتجات

    // 📦 تحقق من البيانات المدخلة
    if (!items || !Array.isArray(items) || items.length === 0) {
      return res.status(400).json({
        success: false,
        message: "الطلب يجب أن يحتوي على منتجات.",
      });
    }

    // 🔍 سجل البيانات للتصحيح (مؤقت فقط)
    console.log("✅ userId:", userId);
    console.log("🛒 items:", items);

    // 🔄 نبدأ معاملة (transaction)
    const client = await pool.connect();
    try {
      await client.query("BEGIN");
      
      console.log("📥 يبدأ إدخال الطلب الآن");
      // 1️⃣ إدراج الطلب
      const orderResult = await client.query(
        `INSERT INTO orders (user_id, status) VALUES ($1, 'pending') RETURNING id`,
        [userId]
      );
      const orderId = orderResult.rows[0].id;

      console.log("🔁 بدء إدخال عناصر الطلب");
      // 2️⃣ إدراج عناصر الطلب
      for (const item of items) {
        const { product_id, quantity } = item;
        
        console.log("📥 يبدأ إدخال الطلب الآن");
        // تأكد من وجود المنتج واحصل على السعر
        const productResult = await client.query(
          `SELECT price FROM products WHERE id = $1`,
          [product_id]
        );

        if (productResult.rows.length === 0) {
          throw new Error(`المنتج برقم ${product_id} غير موجود.`);
        }

        const unit_price = productResult.rows[0].price;

        console.log("📥 يبدأ إدخال الطلب الآن");
        await client.query(
          `INSERT INTO order_items (order_id, product_id, quantity, unit_price)
           VALUES ($1, $2, $3, $4)`,
          [orderId, product_id, quantity, unit_price]
        );
      }

      await client.query("COMMIT");

      return res.status(201).json({
        success: true,
        message: "تم إنشاء الطلب بنجاح.",
        order_id: orderId,
      });
    } catch (error) {
      await client.query("ROLLBACK");
      console.error("❌ خطأ أثناء معاملة الطلب:", error);
      return res.status(500).json({
        success: false,
        message: "فشل في إنشاء الطلب.",
      });
    } finally {
      client.release();
    }
  } catch (error) {
    console.error("❌ خطأ غير متوقع في createOrder:", error);
    return res.status(500).json({
      success: false,
      message: "حدث خطأ غير متوقع أثناء إنشاء الطلب.",
    });
  }
};

