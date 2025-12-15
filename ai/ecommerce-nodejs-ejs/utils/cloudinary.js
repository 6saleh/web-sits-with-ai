const cloudinary = require('cloudinary').v2;
const { CloudinaryStorage } = require('multer-storage-cloudinary');
require('dotenv').config();


const path = require('path');
require('dotenv').config();

cloudinary.config({
  cloud_name: process.env.CLOUDINARY_CLOUD_NAME,
  api_key: process.env.CLOUDINARY_API_KEY,
  api_secret: process.env.CLOUDINARY_API_SECRET
});

exports.uploadImage = async (filePath, folder = 'ecommerce') => {
  try {
    const result = await cloudinary.uploader.upload(filePath, {
      folder,
      use_filename: true,
      unique_filename: false,
      overwrite: true
    });
    return result;
  } catch (error) {
    throw new Error(`Cloudinary upload error: ${error.message}`);
  }
};

exports.deleteImage = async (publicId) => {
  try {
    await cloudinary.uploader.destroy(publicId);
  } catch (error) {
    throw new Error(`Cloudinary delete error: ${error.message}`);
  }
};

exports.uploadMultipleImages = async (files, folder = 'ecommerce/products') => {
  try {
    const uploadPromises = files.map(file => 
      cloudinary.uploader.upload(file.path, { folder })
    );
    return await Promise.all(uploadPromises);
  } catch (error) {
    throw new Error(`Cloudinary multiple upload error: ${error.message}`);
  }
};

module.exports = cloudinary;