package auth

import (
	"context"
	"errors"
	"log"

	"github.com/google/uuid"
	"golang.org/x/crypto/bcrypt"
	user "ecommerce-platform/internal/domain/user"
	"ecommerce-platform/internal/pkg/token"
)

// UserUseCase يحتوي على منطق الأعمال الخاص بالمستخدم
type UserUseCase struct {
userRepo user.UserRepository
}

// NewUserUseCase يعيد instance جديدة
func NewUserUseCase(repo user.UserRepository) *UserUseCase {
return &UserUseCase{userRepo: repo}
}

// Register يُسجل مستخدم جديد
func (uc *UserUseCase) Register(ctx context.Context, email, password, firstName, lastName string) error {
// نتحقق من وجود الإيميل
existing, err := uc.userRepo.GetByEmail(ctx, email)
if err != nil {
		log.Printf("❌ Register error: %v", err)
return err
}
if existing != nil {
return errors.New("email already exists")
}

// نُشفّر كلمة المرور
hashed, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
if err != nil {
return err
}

// نبني كائن المستخدم
u := &user.User{
ID:           uuid.New(),
Email:        email,
FirstName:    firstName,
LastName:     lastName,
PasswordHash: string(hashed),
IsVerified:   false,
}

// نُدخله في الـ DB
return uc.userRepo.Create(ctx, u)
}

func (uc *UserUseCase) Login(ctx context.Context, email, password string) (string, error) {
	u, err := uc.userRepo.GetByEmail(ctx, email)
	if err != nil {
		return "", err
	}
	if u == nil {
		return "", errors.New("invalid credentials")
	}
	if err := bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(password)); err != nil {
		return "", errors.New("invalid credentials")
	}
	return token.Generate(u.ID.String())
}
