-- scripts/init.sql - تهيئة أولية لقاعدة البيانات
-- هذا الملف يُنفذ تلقائيًا عند أول تشغيل لـ PostgreSQL

-- إنشاء extensions المطلوبة
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "citext";  -- للـ case-insensitive emails

-- إنشاء schema للتنظيم
CREATE SCHEMA IF NOT EXISTS ecommerce;

-- تعيين search_path للتطبيق
ALTER DATABASE ecommerce_db SET search_path TO ecommerce, public;

-- إنشاء roles للأمان
CREATE ROLE ecommerce_app WITH LOGIN PASSWORD 'ecommerce_secure_pass_2024';
GRANT CONNECT ON DATABASE ecommerce_db TO ecommerce_app;
GRANT USAGE ON SCHEMA ecommerce TO ecommerce_app;

-- إنشاء tablespace للبيانات الكبيرة (اختياري)
-- CREATE TABLESPACE ecommerce_data LOCATION '/var/lib/postgresql/data/ecommerce';
