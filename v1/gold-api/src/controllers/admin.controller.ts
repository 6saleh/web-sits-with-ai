import { Request, Response } from "express";
import { pool } from "../config/database";

// ✅ جلب جميع المستخدمين
export const getAllUsers = async (req: Request, res: Response) => {
  try {
    const result = await pool.query("SELECT id, name, email, role, created_at FROM users ORDER BY id ASC");
    res.status(200).json({
      success: true,
      users: result.rows,
    });
  } catch (error) {
    console.error("Error fetching users:", error);
    res.status(500).json({ success: false, message: "حدث خطأ أثناء جلب المستخدمين" });
  }
};

// 🗑️ حذف مستخدم
export const deleteUser = async (req: Request, res: Response) => {
  const userId = req.params.id;
  try {
    const result = await pool.query("DELETE FROM users WHERE id = $1 RETURNING *", [userId]);
    if (result.rowCount === 0) {
      return res.status(404).json({ success: false, message: "المستخدم غير موجود" });
    }
    res.status(200).json({
      success: true,
      message: "تم حذف المستخدم بنجاح",
      deletedUser: result.rows[0],
    });
  } catch (error) {
    console.error("Error deleting user:", error);
    res.status(500).json({ success: false, message: "حدث خطأ أثناء حذف المستخدم" });
  }
};

// 🔄 تحديث صلاحية المستخدم (دوره)
export const updateUserRole = async (req: Request, res: Response) => {
  const userId = req.params.id;
  const { role } = req.body;

  const allowedRoles = ["admin", "user"];
  if (!allowedRoles.includes(role)) {
    return res.status(400).json({ success: false, message: "صلاحية غير مسموح بها" });
  }

  try {
    const result = await pool.query("UPDATE users SET role = $1 WHERE id = $2 RETURNING *", [role, userId]);
    if (result.rowCount === 0) {
      return res.status(404).json({ success: false, message: "المستخدم غير موجود" });
    }

    res.status(200).json({
      success: true,
      message: "تم تحديث صلاحية المستخدم بنجاح",
      updatedUser: result.rows[0],
    });
  } catch (error) {
    console.error("Error updating user role:", error);
    res.status(500).json({ success: false, message: "حدث خطأ أثناء تحديث صلاحية المستخدم" });
  }
};

// ✅ إحصائيات لوحة التحكم
export const getAdminDashboard = async (req: Request, res: Response) => {
  try {
    const userCountResult = await pool.query("SELECT COUNT(*) FROM users");
    const productCountResult = await pool.query("SELECT COUNT(*) FROM products");

    const totalUsers = parseInt(userCountResult.rows[0].count, 10);
    const totalProducts = parseInt(productCountResult.rows[0].count, 10);

    res.status(200).json({
      success: true,
      message: "إحصائيات لوحة التحكم",
      data: {
        totalUsers,
        totalProducts,
      },
    });
  } catch (error) {
    console.error("Error loading admin dashboard:", error);
    res.status(500).json({
      success: false,
      message: "حدث خطأ أثناء تحميل بيانات لوحة التحكم",
    });
  }
};

// 📊 إحصائيات لوحة تحكم المشرف
export const getDashboardStats = async (req: Request, res: Response) => {
  try {
    // 🧮 إجمالي عدد المستخدمين
    const usersCountResult = await pool.query("SELECT COUNT(*) FROM users");
    const totalUsers = parseInt(usersCountResult.rows[0].count);

    // 🧮 إجمالي عدد المنتجات
    const productsCountResult = await pool.query("SELECT COUNT(*) FROM products");
    const totalProducts = parseInt(productsCountResult.rows[0].count);

    // 🕵️‍♂️ آخر 5 مستخدمين
    const latestUsersResult = await pool.query(
      "SELECT id, name, email, role, created_at FROM users ORDER BY created_at DESC LIMIT 5"
    );
    const latestUsers = latestUsersResult.rows;

    // 🛒 آخر 5 منتجات
    const latestProductsResult = await pool.query(
      "SELECT id, name, price, stock, image_url, created_at FROM products ORDER BY created_at DESC LIMIT 5"
    );
    const latestProducts = latestProductsResult.rows;

    // ✅ إرسال النتيجة
    res.status(200).json({
      success: true,
      stats: {
        totalUsers,
        totalProducts,
        latestUsers,
        latestProducts,
      },
    });
  } catch (error) {
    console.error("Error in getDashboardStats:", error);
    res.status(500).json({ success: false, message: "حدث خطأ أثناء جلب إحصائيات لوحة التحكم" });
  }
};

