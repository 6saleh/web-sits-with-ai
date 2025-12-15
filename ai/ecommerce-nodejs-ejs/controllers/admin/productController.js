const Product = require('../models/Product');
const Category = require('../models/Category');
const APIFeatures = require('../utils/apiFeatures');
const AppError = require('../utils/appError');
const catchAsync = require('../utils/catchAsync');
const cloudinary = require('../utils/cloudinary');
const authController = require('../controllers/authController');

exports.getAllProducts = catchAsync(async (req, res, next) => {
  const features = new APIFeatures(Product.find(), req.query)
    .filter()
    .sort()
    .limitFields()
    .paginate();
  
  const products = await features.query.populate('category', 'name slug');
  
  res.status(200).render('products/list', {
    title: 'All Products',
    products
  });
});

exports.getProduct = catchAsync(async (req, res, next) => {
  const product = await Product.findById(req.params.id)
    .populate('category', 'name slug')
    .populate({
      path: 'reviews',
      select: 'rating comment user createdAt',
      populate: {
        path: 'user',
        select: 'firstName lastName avatar'
      }
    });

  if (!product) {
    return next(new AppError('No product found with that ID', 404));
  }

  res.status(200).render('products/detail', {
    title: product.name,
    product
  });
});

exports.createProduct = catchAsync(async (req, res, next) => {
  const { name, description, price, category, stock, sku } = req.body;
  
  // Upload images to Cloudinary
  const images = [];
  for (const file of req.files) {
    const result = await cloudinary.uploader.upload(file.path, {
      folder: 'ecommerce/products'
    });
    images.push({
      url: result.secure_url,
      public_id: result.public_id,
      alt: name
    });
  }

  const newProduct = await Product.create({
    name,
    description,
    price,
    category,
    stock,
    sku,
    images,
    createdBy: req.user._id
  });

  res.status(201).json({
    status: 'success',
    data: {
      product: newProduct
    }
  });
});

exports.updateProduct = catchAsync(async (req, res, next) => {
  const product = await Product.findById(req.params.id);
  
  if (!product) {
    return next(new AppError('No product found with that ID', 404));
  }

  // Handle image updates
  if (req.files && req.files.length > 0) {
    // Delete old images from Cloudinary
    for (const image of product.images) {
      await cloudinary.uploader.destroy(image.public_id);
    }
    
    // Upload new images
    const images = [];
    for (const file of req.files) {
      const result = await cloudinary.uploader.upload(file.path, {
        folder: 'ecommerce/products'
      });
      images.push({
        url: result.secure_url,
        public_id: result.public_id,
        alt: req.body.name || product.name
      });
    }
    req.body.images = images;
  }

  const updatedProduct = await Product.findByIdAndUpdate(
    req.params.id,
    req.body,
    {
      new: true,
      runValidators: true
    }
  );

  res.status(200).json({
    status: 'success',
    data: {
      product: updatedProduct
    }
  });
});

exports.deleteProduct = catchAsync(async (req, res, next) => {
  const product = await Product.findById(req.params.id);
  
  if (!product) {
    return next(new AppError('No product found with that ID', 404));
  }

  // Delete images from Cloudinary
  for (const image of product.images) {
    await cloudinary.uploader.destroy(image.public_id);
  }

  await Product.findByIdAndDelete(req.params.id);

  res.status(204).json({
    status: 'success',
    data: null
  });
});