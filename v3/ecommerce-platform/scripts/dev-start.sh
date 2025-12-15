#!/bin/bash
# scripts/dev-start.sh - تشغيل التطوير بخطوة واحدة

set -e  # إيقاف عند أول خطأ

echo "🚀 بدء تشغيل بيئة التطوير..."

# التحقق من التوافقية
./scripts/validate-config.sh

# إيقاف الخدمات القديمة
echo "🛑 إيقاف الخدمات القديمة..."
docker-compose down

# إعادة البناء
echo "🏗️ إعادة بناء الصور..."
docker-compose build --no-cache

# تشغيل الخدمات
echo "▶️ تشغيل الخدمات..."
docker-compose up -d

# انتظار الخدمات
echo "⏳ انتظار قواعد البيانات..."
sleep 10

# التحقق من الصحة
echo "🩺 فحص صحة الخدمات..."
docker-compose ps

# عرض السجلات
echo "📋 عرض السجلات..."
docker-compose logs -f --tail=50 api
