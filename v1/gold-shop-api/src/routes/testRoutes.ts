import { Router } from 'express';
import { authenticateToken, authenticate } from '../middlewares/authMiddleware';

const router = Router();

router.get('/protected', authenticateToken, (req, res) => {
  res.json({
    message: 'تم الدخول للروت المحمي بنجاح',
    user: req.user,
  });
});

export default router;

