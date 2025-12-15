// models/post.go - Post model and related functions
package models

import (
	"time"

	"gorm.io/gorm"
)

// Post represents a blog post
type Post struct {
	ID        uint      `json:"id" gorm:"primaryKey"`
	Title     string    `json:"title" gorm:"not null"`
	Content   string    `json:"content" gorm:"type:text"`
	UserID    uint      `json:"user_id" gorm:"not null"`
	User      User      `json:"user" gorm:"foreignKey:UserID"` // Belongs to User
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}

// CreatePost creates a new blog post
func CreatePost(db *gorm.DB, title, content string, userID uint) (*Post, error) {
	post := &Post{
		Title:   title,
		Content: content,
		UserID:  userID,
	}
	
	err := db.Create(post).Error
	if err != nil {
		return nil, err
	}
	
	return post, nil
}

// GetAllPosts retrieves all posts with user information
func GetAllPosts(db *gorm.DB) ([]Post, error) {
	var posts []Post
	err := db.Preload("User").Order("created_at desc").Find(&posts).Error
	return posts, err
}

// GetPostByID retrieves a post by ID with user information
func GetPostByID(db *gorm.DB, id uint) (*Post, error) {
	var post Post
	err := db.Preload("User").First(&post, id).Error
	if err != nil {
		return nil, err
	}
	return &post, nil
}

// GetPostsByUserID retrieves all posts by a specific user
func GetPostsByUserID(db *gorm.DB, userID uint) ([]Post, error) {
	var posts []Post
	err := db.Where("user_id = ?", userID).Order("created_at desc").Find(&posts).Error
	return posts, err
}

// UpdatePost updates an existing post
func UpdatePost(db *gorm.DB, id uint, title, content string, userID uint) error {
	return db.Model(&Post{}).Where("id = ? AND user_id = ?", id, userID).Updates(Post{
		Title:   title,
		Content: content,
	}).Error
}

// DeletePost deletes a post (only if it belongs to the user)
func DeletePost(db *gorm.DB, id uint, userID uint) error {
	return db.Where("id = ? AND user_id = ?", id, userID).Delete(&Post{}).Error
}
