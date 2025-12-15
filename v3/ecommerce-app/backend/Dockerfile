# 1. استخدم صورة Go الرسمية
FROM golang:1.24.4-alpine

# 2. أنصب الأدوات الأساسية
RUN apk add --no-cache git

# 3. أنشئ مجلد للتطبيق داخل الحاوية
WORKDIR /app

# 4. انسخ ملفات go.mod و go.sum لتثبيت الاعتماديات أولاً
COPY go.mod ./
COPY go.sum ./
RUN go mod download

# 5. انسخ باقي ملفات المشروع
COPY . .

# 6. بناء المشروع
RUN go build -o main .

# 7. تحديد الأمر الذي سيشغل التطبيق
CMD ["./main"]

