const mongoose = require('mongoose');
const AppError = require('../utils/appError');

const connectDB = async () => {
  try {
    await mongoose.connect(process.env.MONGODB_URI, {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    });
    console.log('MongoDB Connected...');
  } catch (err) {
    console.error('MongoDB Connection Error:', err.message);
    throw new AppError('Database connection failed', 500);
  }
};

mongoose.connection.on('error', (err) => {
  console.error('MongoDB Error:', err);
});

module.exports = connectDB;