// lib/db.ts
// ملف الاتصال الآمن بقاعدة البيانات PostgreSQL عبر Prisma

import { PrismaClient } from '@prisma/client'

// تعريف متغير global لـ Prisma (لتجنب إنشاء اتصالات متعددة في التطوير)
declare global {
  var prisma: PrismaClient | undefined
}

// إنشاء instance واحد من PrismaClient
// في بيئة التطوير: نحفظ الـ instance في globalThis لتجنب Hot Reload المتكرر
// في بيئة الإنتاج: نُنشئ instance جديد في كل مرة
const prisma = globalThis.prisma || new PrismaClient({
  // إعدادات Prisma
  log: [
    // في بيئة التطوير، نعرض جميع الاستعلامات
    ...(process.env.NODE_ENV === 'development' ? ['query', 'error', 'warn'] : ['error']),
  ],
  // إعدادات أخرى للأداء
  datasourceUrl: process.env.DATABASE_URL, // رابط قاعدة البيانات من .env.local
})

// في بيئة التطوير فقط، نحفظ الـ instance لتجنب إنشاء اتصالات جديدة عند Hot Reload
if (process.env.NODE_ENV === 'development') {
  globalThis.prisma = prisma
}

// تصدير الـ instance ليُستخدم في باقي أجزاء التطبيق
export { prisma }

// دالة مساعدة للتحقق من اتصال قاعدة البيانات
export async function connectToDatabase() {
  try {
    // اختبار الاتصال
    await prisma.$connect()
    console.log('✅ تم الاتصال بقاعدة البيانات بنجاح')
    return true
  } catch (error) {
    console.error('❌ فشل الاتصال بقاعدة البيانات:', error)
    return false
  }
}

// دالة مساعدة لقطع الاتصال (مفيدة عند إغلاق التطبيق)
export async function disconnectFromDatabase() {
  try {
    await prisma.$disconnect()
    console.log('✅ تم قطع الاتصال بقاعدة البيانات')
  } catch (error) {
    console.error('❌ خطأ في قطع الاتصال:', error)
  }
}

// دالة مساعدة لتنفيذ استعلام مع معالجة الأخطاء
export async function executeQuery<T>(
  queryFn: () => Promise<T>,
  errorMessage: string = 'حدث خطأ في قاعدة البيانات'
): Promise<{ data: T | null; error: string | null }> {
  try {
    const data = await queryFn()
    return { data, error: null }
  } catch (error) {
    console.error(`${errorMessage}:`, error)
    return { 
      data: null, 
      error: error instanceof Error ? error.message : 'خطأ غير معروف' 
    }
  }
}

// تصدير افتراضي للـ instance
export default prisma
