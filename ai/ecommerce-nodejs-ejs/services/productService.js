const Product = require('../models/Product');
const Category = require('../models/Category');
const APIFeatures = require('../utils/apiFeatures');
const AppError = require('../utils/appError');
const cloudinary = require('../utils/cloudinary');

exports.getAllProducts = async (query) => {
  const features = new APIFeatures(Product.find(), query)
    .filter()
    .sort()
    .limitFields()
    .paginate();

  const products = await features.query.populate('category', 'name slug');
  return products;
};

exports.getProductById = async (id) => {
  const product = await Product.findById(id)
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
    throw new AppError('Product not found', 404);
  }

  return product;
};

exports.createProduct = async (productData, userId) => {
  // Handle image upload
  if (productData.images && productData.images.length > 0) {
    const images = [];
    for (const image of productData.images) {
      const result = await cloudinary.uploader.upload(image.path, {
        folder: 'ecommerce/products'
      });
      images.push({
        url: result.secure_url,
        public_id: result.public_id
      });
    }
    productData.images = images;
  }

  const product = await Product.create({
    ...productData,
    createdBy: userId
  });

  return product;
};

exports.updateProduct = async (id, productData, userId) => {
  const product = await Product.findById(id);
  if (!product) {
    throw new AppError('Product not found', 404);
  }

  // Handle image updates
  if (productData.images && productData.images.length > 0) {
    // Delete old images from Cloudinary
    for (const image of product.images) {
      await cloudinary.uploader.destroy(image.public_id);
    }

    // Upload new images
    const images = [];
    for (const image of productData.images) {
      const result = await cloudinary.uploader.upload(image.path, {
        folder: 'ecommerce/products'
      });
      images.push({
        url: result.secure_url,
        public_id: result.public_id
      });
    }
    productData.images = images;
  }

  const updatedProduct = await Product.findByIdAndUpdate(
    id,
    productData,
    {
      new: true,
      runValidators: true
    }
  );

  return updatedProduct;
};

exports.deleteProduct = async (id) => {
  const product = await Product.findById(id);
  if (!product) {
    throw new AppError('Product not found', 404);
  }

  // Delete images from Cloudinary
  for (const image of product.images) {
    await cloudinary.uploader.destroy(image.public_id);
  }

  await Product.findByIdAndDelete(id);
};

exports.getProductsByCategory = async (categoryId) => {
  const products = await Product.find({ category: categoryId })
    .populate('category', 'name slug');

  return products;
};

exports.searchProducts = async (searchTerm) => {
  const products = await Product.find({
    $text: { $search: searchTerm }
  }, {
    score: { $meta: 'textScore' }
  }).sort({
    score: { $meta: 'textScore' }
  }).populate('category', 'name slug');

  return products;
};