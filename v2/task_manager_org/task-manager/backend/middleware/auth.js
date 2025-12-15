const jwt = require('jsonwebtoken');

const protect = (req, res, next) => {
  const token = req.header('x-auth-token');

  // التحقق من وجود الرمز
  if (!token) {
    return res.status(401).json({ message: 'No token, authorization denied' });
  }

  try {
    // التحقق من صلاحية الرمز
    const decoded = jwt.verify(token, 'your_jwt_secret_key'); // استخدم نفس المفتاح السري
    req.user = decoded.id; // إضافة معرف المستخدم إلى الطلب
    next(); // الانتقال إلى المسار التالي
  } catch (err) {
    res.status(401).json({ message: 'Token is not valid' });
  }
};

module.exports = protect;
