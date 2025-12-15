// database.go
package main

import (
"gorm.io/driver/sqlite"
"gorm.io/gorm"
)

type User struct {
gorm.Model
Email    string `gorm:"unique"`
Password string // في الواقع يُخزّن مشفّر
Role     string `gorm:"default:user"` // admin أو user
}

type RefreshToken struct {
gorm.Model
Token  string `gorm:"unique"`
UserID uint
User   User   `gorm:"constraint:OnDelete:CASCADE;"`
}

func initDB() *gorm.DB {
db, err := gorm.Open(sqlite.Open("app.db"), &gorm.Config{})
if err != nil {
panic("فشل الاتصال بقاعدة البيانات")
}
db.AutoMigrate(&User{}, &RefreshToken{}, &Todo{}) // Todo من المراحل السابقة
return db
}
