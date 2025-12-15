FROM node:20-alpine
WORKDIR /app/frontend
# انسخ فقط package.json أولاً للاستفادة من كاش Docker عند تثبيت الحزم
COPY frontend/package.json ./
RUN npm install
# انسخ باقي الملفات
COPY frontend/ ./
EXPOSE 5173
# تشغيل سيرفر التطوير Vite بحيث يقبل الاتصالات من أي عنوان
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
