package db

import (
    "log"
    "os"
    "time"

    "gorm.io/driver/postgres"
    "gorm.io/gorm"
)

var DB *gorm.DB

func Connect() error {
    dsn := os.Getenv("DATABASE_URL")
    
    // ⚠️ تأكد من أن DATABASE_URL مُعرّف في الإنتاج
    if dsn == "" {
        log.Println("تحذير: DATABASE_URL غير معرّف، يتم استخدام الإعدادات الافتراضية (للتطوير فقط)")

    }

    var err error
    DB, err = gorm.Open(postgres.Open(dsn), &gorm.Config{
        // تحسينات اختيارية
        PrepareStmt:            true, // تحسين الأداء بتحضير الاستعلامات
        SkipDefaultTransaction: true, // إيقاف المعاملات الافتراضية (تحسين الأداء)
    })
    if err != nil {
        return err
    }

    // ✅ تهيئة اتصال قاعدة البيانات الخام (لضبط الإعدادات مثل عدد الاتصالات)
    sqlDB, err := DB.DB()
    if err != nil {
        return err
    }

    // ⚙️ إعدادات الاتصال
    sqlDB.SetMaxOpenConns(25)
    sqlDB.SetMaxIdleConns(5)
    sqlDB.SetConnMaxLifetime(5 * time.Minute)

    // ✅ اختبار الاتصال
    if err := sqlDB.Ping(); err != nil {
        return err
    }

    log.Println("اتصل بقاعدة البيانات بنجاح")
    return nil
}
