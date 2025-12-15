#!/bin/bash

# إنشاء المجلد الجذري
mkdir -p ecommerce-project
cd ecommerce-project || exit

# إنشاء الملفات الجذرية
echo "# Ignore files for Docker build" > .dockerignore
echo "# Docker Compose configuration for backend (Go) and frontend (Vue.js)" > docker-compose.yml

# === Backend structure ===
mkdir -p backend/{api/{handlers,routes,middleware},config,models,database,services,utils}

# إنشاء ملفات backend الأساسية مع التعليقات
cat <<EOL > backend/go.mod
// Go modules file - define module name and dependencies
module ecommerce-project/backend

go 1.22
EOL

cat <<EOL > backend/main.go
// Entry point for the Go backend application
package main

import "fmt"

func main() {
    fmt.Println("Backend server starting...")
}
EOL

# Backend subfolders
echo "// Request handlers for API endpoints" > backend/api/handlers/.keep
echo "// API route definitions" > backend/api/routes/.keep
echo "// Middleware functions (e.g., auth, logging)" > backend/api/middleware/.keep
echo "// Application configuration (DB connection, ports, env vars)" > backend/config/.keep
echo "// Database models (structs for tables)" > backend/models/.keep
echo "// Database connection setup" > backend/database/.keep
echo "// Business logic services" > backend/services/.keep
echo "// Helper utility functions" > backend/utils/.keep

# === Frontend structure ===
mkdir -p frontend/src/{assets,components,views,router}

# إنشاء ملفات frontend الأساسية مع التعليقات
cat <<EOL > frontend/package.json
{
  "name": "ecommerce-frontend",
  "version": "1.0.0",
  "description": "Vue.js frontend for eCommerce project",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "serve": "vite preview"
  },
  "dependencies": {},
  "devDependencies": {}
}
EOL

cat <<EOL > frontend/src/main.js
// Entry point for Vue.js application
import { createApp } from 'vue'
import App from './App.vue'
import './assets/style.css'

createApp(App).mount('#app')
EOL

echo "// Global assets like images and fonts" > frontend/src/assets/.keep
echo "// Reusable Vue components" > frontend/src/components/.keep
echo "// Page views (Home, Product, Cart)" > frontend/src/views/.keep
echo "// Vue Router configuration" > frontend/src/router/.keep
echo "// TailwindCSS configuration" > frontend/tailwind.config.js
echo "// PostCSS configuration" > frontend/postcss.config.js

# === Dockerfiles ===
mkdir -p dockerfiles
echo "# Dockerfile for backend Go service" > dockerfiles/backend.Dockerfile
echo "# Dockerfile for frontend Vue.js service" > dockerfiles/frontend.Dockerfile

echo "✅ تم إنشاء بنية المشروع مع التعليقات التوضيحية بنجاح!"
