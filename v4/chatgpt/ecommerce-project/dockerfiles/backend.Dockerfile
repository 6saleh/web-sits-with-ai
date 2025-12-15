# Builder image: يبني الباينري
FROM golang:1.23-alpine AS builder
RUN apk add --no-cache git
WORKDIR /src
# ننسخ ملفات go.mod ثم ننزل التبعيات لتحسين الكاش
COPY backend/go.mod backend/ .
WORKDIR /src/backend
RUN go env -w GOPROXY=https://proxy.golang.org,direct
RUN go mod download
# ننسخ باقي ملفات المشروع
COPY backend/ .
# نبني الباينري
RUN CGO_ENABLED=0 go build -o /app/backend .

# Runtime image: صورة صغيرة لتشغيل الباينري
FROM alpine:3.18
RUN apk add --no-cache ca-certificates
COPY --from=builder /app/backend /usr/local/bin/backend
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/backend"]
