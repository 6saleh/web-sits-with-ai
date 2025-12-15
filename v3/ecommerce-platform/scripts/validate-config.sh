#!/bin/bash
# scripts/validate-config.sh - للتحقق من التوافقية

echo "🔍 التحقق من توافق الإعدادات..."

# التحقق من وجود .env
if [ ! -f .env ]; then
    echo "❌ ملف .env غير موجود"
    exit 1
fi

# التحقق من المتغيرات المطلوبة
required_vars=(
    "DB_PASSWORD"
    "APP_PORT"
    "JWT_SECRET"
)

for var in "${required_vars[@]}"; do
    if [ -z "$(grep -E "^$var=" .env)" ]; then
        echo "❌ متغير $var غير موجود في .env"
        exit 1
    fi
done

# التحقق من قيم متطابقة
docker_db_name=$(grep "POSTGRES_DB=" docker-compose.yml | cut -d'=' -f2 | tr -d ' ')
env_db_name=$(grep "DB_NAME=" .env | cut -d'=' -f2)

if [ "$docker_db_name" != "$env_db_name" ]; then
    echo "❌ POSTGRES_DB ($docker_db_name) != DB_NAME ($env_db_name)"
    exit 1
fi

echo "✅ جميع الإعدادات متطابقة!"
