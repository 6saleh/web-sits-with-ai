const morgan = require('morgan');
const fs = require('fs');
const path = require('path');

const accessLogStream = fs.createWriteStream(
  path.join(__dirname, '../../logs/access.log'),
  { flags: 'a' }
);

const devFormat = ':method :url :status :response-time ms - :res[content-length]';
const prodFormat = ':remote-addr - :remote-user [:date[clf]] ":method :url HTTP/:http-version" :status :res[content-length] ":referrer" ":user-agent"';

exports.devLogger = morgan(devFormat, {
  stream: process.env.NODE_ENV === 'development' ? process.stdout : accessLogStream
});

exports.prodLogger = morgan(prodFormat, {
  stream: accessLogStream,
  skip: (req, res) => res.statusCode < 400
});

exports.errorLogger = (err, req, res, next) => {
  const errorLogStream = fs.createWriteStream(
    path.join(__dirname, '../../logs/error.log'),
    { flags: 'a' }
  );

  const logMessage = `[${new Date().toISOString()}] ${req.method} ${req.url} ${err.statusCode || 500} - ${err.message}\n${err.stack}\n\n`;
  errorLogStream.write(logMessage);
  
  next(err);
};