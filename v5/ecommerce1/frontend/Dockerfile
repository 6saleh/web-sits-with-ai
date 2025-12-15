# Build stage
FROM node:18-alpine as build

WORKDIR /app

# تثبيت التبعيات
COPY package*.json ./
RUN npm install

# إضافة ملف env.d.ts
RUN echo "/// <reference types=\"vite/client\" />\\n\\ninterface ImportMetaEnv {\\n  readonly VITE_API_BASE_URL: string\\n  readonly VITE_ENABLE_MOCKS: string\\n}\\n\\ninterface ImportMeta {\\n  readonly env: ImportMetaEnv\\n}" > src/env.d.ts

# نسخ باقي الملفات
COPY . .

# بناء المشروع
RUN npm run build

# مرحلة الإنتاج
FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html
COPY ./infrastructure/nginx/default.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
