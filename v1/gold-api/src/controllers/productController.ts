import { Request, Response, NextFunction } from "express";
import { pool } from "../config/database"; // تأكد من المسار الصحيح

export const createProduct = async (req: Request, res: Response) => {
  const { name, description, price, stock, imageUrl } = req.body;

  if (!name || price == null || stock == null) {
    return res.status(400).json({
      success: false,
      message: "❌ الاسم، السعر، والمخزون مطلوبة",
    });
  }

  try {
    const result = await pool.query(
      `INSERT INTO products (name, description, price, stock, image_url)
       VALUES ($1, $2, $3, $4, $5)
       RETURNING *`,
      [name, description || "", price, stock, imageUrl || null]
    );

    return res.status(201).json({
      success: true,
      message: "✅ تم إنشاء المنتج بنجاح",
      product: result.rows[0],
    });
  } catch (error) {
    console.error("❌ خطأ في إنشاء المنتج:", error);
    return res.status(500).json({
      success: false,
      message: "⚠️ حدث خطأ أثناء إنشاء المنتج",
    });
  }
};


export const getAllProducts = async (req: Request, res: Response) => {
  try {
    const result = await pool.query("SELECT * FROM products ORDER BY created_at DESC");
    return res.status(200).json({
      success: true,
      products: result.rows,
    });
  } catch (error) {
    console.error("Error fetching products:", error);
    return res.status(500).json({ success: false, message: "حدث خطأ أثناء جلب المنتجات." });
  }
};

// جلب منتج واحد حسب الـ id
export const getProductById = async (req: Request, res: Response) => {
  const productId = req.params.id;

  try {
    const result = await pool.query('SELECT * FROM products WHERE id = $1', [productId]);

    if (result.rows.length === 0) {
      return res.status(404).json({ message: 'المنتج غير موجود' });
    }

    return res.status(200).json({ product: result.rows[0] });
  } catch (error) {
    console.error('خطأ في جلب المنتج:', error);
    return res.status(500).json({ message: 'حدث خطأ أثناء جلب المنتج' });
  }
};

export const updateProduct = async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { id } = req.params;
    const { name, description, price, stock, image_url } = req.body;

    const product = await pool.query('SELECT * FROM products WHERE id = $1', [id]);
    if (product.rows.length === 0) {
      return res.status(404).json({ message: 'Product not found' });
    }

    const updated = await pool.query(
      `UPDATE products 
       SET name = $1, description = $2, price = $3, stock = $4, image_url = $5, updated_at = NOW()
       WHERE id = $6 RETURNING *`,
      [name, description, price, stock, image_url, id]
    );

    return res.status(200).json({
      message: 'Product updated successfully',
      product: updated.rows[0],
    });
  } catch (err) {
    next(err);
  }
};


export const deleteProduct = async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { id } = req.params;

    // 1. تحقق من وجود المنتج أولاً
    const checkResult = await pool.query('SELECT * FROM products WHERE id = $1', [id]);

    if (checkResult.rowCount === 0) {
      return res.status(404).json({ success: false, message: 'المنتج غير موجود' });
    }

    // 2. احذف المنتج
    await pool.query('DELETE FROM products WHERE id = $1', [id]);

    // 3. أعد استجابة نجاح
    res.status(200).json({
      success: true,
      message: 'تم حذف المنتج بنجاح',
    });
  } catch (error) {
    next(error); // مرر الخطأ إلى middleware الخاص بالأخطاء
  }
};

