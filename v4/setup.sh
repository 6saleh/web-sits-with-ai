#!/bin/bash

# اسم المشروع
PROJECT="digital-store"

echo "🔧 جاري إنشاء هيكل مشروع $PROJECT ..."

# إنشاء المجلد الرئيسي
mkdir -p $PROJECT

# الانتقال داخله
cd $PROJECT || exit

# إنشاء ملفات المستوى الأعلى
touch app.py requirements.txt docker-compose.yml

# إنشاء مجلدات القوالب وملفات HTML
mkdir -p templates
touch templates/base.html templates/index.html templates/cart.html

# إنشاء مجلد static/css مع ملف tailwind.css
mkdir -p static/css
touch static/css/tailwind.css

# إنشاء مجلد بيانات MongoDB
mkdir -p data/db

echo "✅ تم إنشاء هيكل المشروع بنجاح:"
tree -a

