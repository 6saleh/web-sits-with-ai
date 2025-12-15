const express = require('express');
const router = express.Router();
const productController = require('../../controllers/admin/productController');
const { restrictToAdmin } = require('../../middlewares/adminMiddleware');
const { upload, uploadToCloudinary } = require('../../middlewares/uploadMiddleware');

router.use(restrictToAdmin);

router.route('/')
  .get(productController.getAllProducts)
  .post(upload.array('images', 5), uploadToCloudinary('images', 'products'), productController.createProduct);

router.route('/:id')
  .get(productController.getProduct)
  .patch(upload.array('images', 5), uploadToCloudinary('images', 'products'), productController.updateProduct)
  .delete(productController.deleteProduct);

module.exports = router;