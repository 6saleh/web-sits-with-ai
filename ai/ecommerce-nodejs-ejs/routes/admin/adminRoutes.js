const express = require('express');
const router = express.Router();
const adminController = require('../../controllers/admin/adminController');
const { restrictToAdmin } = require('../../middlewares/adminMiddleware');

router.use(restrictToAdmin);

router.get('/dashboard', adminController.getDashboardStats);
router.get('/users', adminController.getAllUsers);
router.patch('/users/:id', adminController.updateUser);
router.delete('/users/:id', adminController.deleteUser);

module.exports = router;