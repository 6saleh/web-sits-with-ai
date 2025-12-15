import express from "express";
import { createProduct,
  getAllProducts,
  getProductById,
  deleteProduct,
  updateProduct   } from "../controllers/productController";
import { authorizeRoles } from "../middleware/auth.middleware";



const router = express.Router();

// 🆕 إنشاء منتج جديد (مؤقتًا متاح للجميع)
router.post("/", createProduct);
// جلب كل المنتجات
router.get("/", getAllProducts);
// إضافة مسار جلب المنتج بالـ id
router.get('/:id', getProductById);
router.put('/:id', authorizeRoles('admin'), updateProduct);
router.delete('/:id', authorizeRoles('admin'), deleteProduct);



export default router;

