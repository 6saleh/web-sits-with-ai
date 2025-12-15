package domain

import (
	"time"
	"github.com/google/uuid"
	"context"
)

type User struct {
ID           uuid.UUID
Email        string
FirstName    string
LastName     string
PasswordHash string
Phone        string
IsVerified   bool
CreatedAt    time.Time
UpdatedAt    time.Time
}

type UserRepository interface {
Create(ctx context.Context, user *User) error
GetByEmail(ctx context.Context, email string) (*User, error)
GetByID(ctx context.Context, id uuid.UUID) (*User, error)
}

type UserUseCase interface {
Register(ctx context.Context, email, password, firstName, lastName string) error
}
