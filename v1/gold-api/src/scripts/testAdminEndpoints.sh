#!/bin/bash

BASE_URL="http://localhost:5000/api/v1"
ADMIN_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOjEsImVtYWlsIjoiYWRtaW5AZXhhbXBsZS5jb20iLCJyb2xlIjoiYWRtaW4iLCJpYXQiOjE3NTMxN
Tg2NjUsImV4cCI6MTc1Mzc2MzQ2NX0.WcZ8HR8RxpwxMiYxmpum9CNn_rI49-rKHgf88UkL_UU"
USER_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOjEsImVtYWlsIjoiYWRtaW5AZXhhbXBsZS5jb20iLCJyb2xlIjoiYWRtaW4iLCJpYXQiOjE3NTMxN
Tg2NjUsImV4cCI6MTc1Mzc2MzQ2NX0.WcZ8HR8RxpwxMiYxmpum9CNn_rI49-rKHgf88UkL_UU"

print_response() {
  TMP_FILE=$(mktemp)
  curl -s -X "$1" "$2" \
    -H "Authorization: Bearer $3" \
    -H "Content-Type: application/json" \
    ${4:+-d "$4"} > "$TMP_FILE"

  echo "📤 الطلب: $1 $2"
  echo "📥 الرد:"
  cat "$TMP_FILE" | jq . 2>/dev/null || cat "$TMP_FILE"
  echo "--------------------------"
  rm "$TMP_FILE"
}

echo "📋 ✅ اختبار: Get All Users (كمشرف)"
print_response "GET" "$BASE_URL/users" "Bearer $ADMIN_TOKEN"

echo "🚫 ❌ اختبار: Get All Users (كمستخدم عادي - يجب أن يُرفض)"
print_response "GET" "$BASE_URL/users" "Bearer $USER_TOKEN"

echo "🟨 تحديث دور مستخدم (id=2 إلى admin)"
print_response "PATCH" "$BASE_URL/users/2" "Bearer $ADMIN_TOKEN" '{"role": "admin"}'

echo "🗑️ حذف مستخدم (id=3)"
print_response "DELETE" "$BASE_URL/users/3" "Bearer $ADMIN_TOKEN"

