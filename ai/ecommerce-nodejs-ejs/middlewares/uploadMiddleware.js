const multer = require('multer');
const path = require('path');
const AppError = require('../utils/appError');
const cloudinary = require('../utils/cloudinary');

// Multer configuration for local storage
const multerStorage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, path.join(__dirname, '../public/uploads'));
  },
  filename: (req, file, cb) => {
    const ext = file.mimetype.split('/')[1];
    cb(null, `product-${req.user.id}-${Date.now()}.${ext}`);
  }
});

// Multer filter to accept only images
const multerFilter = (req, file, cb) => {
  if (file.mimetype.startsWith('image')) {
    cb(null, true);
  } else {
    cb(new AppError('Not an image! Please upload only images.', 400), false);
  }
};

// Upload to local storage
exports.upload = multer({
  storage: multerStorage,
  fileFilter: multerFilter,
  limits: { fileSize: 5 * 1024 * 1024 } // 5MB
});

// Upload to Cloudinary
exports.uploadToCloudinary = (fieldName, folder) => {
  return async (req, res, next) => {
    try {
      if (!req.file) return next();

      const result = await cloudinary.uploader.upload(req.file.path, {
        folder: `ecommerce/${folder}`,
        width: 800,
        height: 800,
        crop: 'fill'
      });

      req.body[fieldName] = {
        url: result.secure_url,
        public_id: result.public_id
      };

      next();
    } catch (err) {
      next(err);
    }
  };
};