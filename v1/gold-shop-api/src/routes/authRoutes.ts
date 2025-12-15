import { Router } from 'express';
import { AuthController } from '../controllers/AuthController';
import { getAllUsers } from '../controllers/AuthController';


const router = Router();

router.post('/register', AuthController.register);
router.post('/login', AuthController.login);
router.get('/users', getAllUsers); // مسار مؤقت لعرض كل المستخدمين


export default router;

