const jwt = require('jsonwebtoken');

const protect = (req, res, next) => {
  let token;

  console.log('Auth middleware: Checking headers...');
  console.log('Authorization header:', req.headers.authorization);

  if (req.headers.authorization && req.headers.authorization.startsWith('Bearer')) {
    try {
      token = req.headers.authorization.split(' ')[1];
      console.log('Token extracted:', token);
      console.log('JWT_SECRET:', process.env.JWT_SECRET ? 'Loaded' : 'NOT LOADED'); // تحقق من تحميل المفتاح السري
      
      const decoded = jwt.verify(token, process.env.JWT_SECRET);
      console.log('Token decoded:', decoded);
      req.user = decoded; 
      next(); 
    } catch (error) {
      console.error('Token verification failed:', error);
      res.status(401).json({ message: 'Not authorized, token failed' });
    }
  } else {
    console.log('No Authorization header or not Bearer token.');
    res.status(401).json({ message: 'Not authorized, no token' });
  }
};

module.exports = protect;
