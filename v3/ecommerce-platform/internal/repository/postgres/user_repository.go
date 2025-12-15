package postgres

import (
	"context"
	"database/sql"
user	"ecommerce-platform/internal/domain/user"
	"github.com/google/uuid"
)

type userRepository struct {
	db *sql.DB
}

func NewUserRepository(db *sql.DB) user.UserRepository {
	return &userRepository{db: db}
}

func (r *userRepository) Create(ctx context.Context, u *user.User) error {
	const query = `
		INSERT INTO users (id, email, first_name, last_name, password_hash, phone, is_verified)
		VALUES ($1, $2, $3, $4, $5, $6, $7)
	`
	_, err := r.db.ExecContext(ctx, query,
		u.ID, u.Email, u.FirstName, u.LastName, u.PasswordHash, u.Phone, u.IsVerified)
	return err
}

func (r *userRepository) GetByEmail(ctx context.Context, email string) (*user.User, error) {
	const query = `
		SELECT id, email, first_name, last_name, password_hash, phone, is_verified, created_at, updated_at
		FROM users
		WHERE email = $1
	`
	var u user.User
	err := r.db.QueryRowContext(ctx, query, email).Scan(
		&u.ID, &u.Email, &u.FirstName, &u.LastName, &u.PasswordHash,
		&u.Phone, &u.IsVerified, &u.CreatedAt, &u.UpdatedAt,
	)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	return &u, err
}

func (r *userRepository) GetByID(ctx context.Context, id uuid.UUID) (*user.User, error) {
	const query = `
		SELECT id, email, first_name, last_name, password_hash, phone, is_verified, created_at, updated_at
		FROM users
		WHERE id = $1
	`
	var u user.User
	err := r.db.QueryRowContext(ctx, query, id).Scan(
		&u.ID, &u.Email, &u.FirstName, &u.LastName, &u.PasswordHash,
		&u.Phone, &u.IsVerified, &u.CreatedAt, &u.UpdatedAt,
	)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	return &u, err
}
