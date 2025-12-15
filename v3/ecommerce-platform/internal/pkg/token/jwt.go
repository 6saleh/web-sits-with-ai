package token

import (
	"time"
	"github.com/golang-jwt/jwt/v5"
)

var jwtSecret = []byte("dev-secret-key")

func Generate(userID string) (string, error) {
	claims := jwt.MapClaims{
		"sub": userID,
		"exp": time.Now().Add(24 * time.Hour).Unix(),
	}
	token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
	return token.SignedString(jwtSecret)
}
