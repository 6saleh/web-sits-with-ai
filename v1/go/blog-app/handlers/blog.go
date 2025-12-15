// handlers/blog.go - Blog handlers for public pages
package handlers

import (
	"blog-app/models"
	"fmt"
	"log"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

// BlogHandler handles blog-related requests
type BlogHandler struct {
	db *gorm.DB
}

// NewBlogHandler creates a new BlogHandler
func NewBlogHandler(db *gorm.DB) *BlogHandler {
	return &BlogHandler{db: db}
}

// GetAllPosts displays all blog posts on the homepage
func (h *BlogHandler) GetAllPosts(c *gin.Context) {
	// Get all posts from database
	posts, err := models.GetAllPosts(h.db)
	fmt.Printf("Posts: %+v\nError: %v\n", posts, err) // Debug line
	
	if err != nil {
		log.Printf("Error getting posts: %v", err)
		c.HTML(http.StatusInternalServerError, "blog.html", gin.H{
			"error": "Failed to load blog posts",
		})
		return
	}

	// Check if user is logged in by trying to get user info from context
	_, exists := c.Get("user_id")
	var isLoggedIn bool
	var username string
	
	if exists {
		isLoggedIn = true
		if uname, ok := c.Get("username"); ok {
			username = uname.(string)
		}
	}

	// Render the blog page with all posts
	c.HTML(http.StatusOK, "blog.html", gin.H{
		"title":      "Blog Posts",
		"posts":      posts,
		"isLoggedIn": isLoggedIn,	
		"username":   username,
	})
}

// GetPost displays a single blog post
func (h *BlogHandler) GetPost(c *gin.Context) {
	// Get post ID from URL parameter
	idStr := c.Param("id")
	id, err := strconv.ParseUint(idStr, 10, 32)
	if err != nil {
		log.Printf("Invalid post ID format: %s", idStr)
		c.HTML(http.StatusBadRequest, "post.html", gin.H{
			"error": "Invalid post ID",
		})
		return
	}

	// Validate ID range
	if id == 0 {
		log.Printf("Post ID cannot be zero")
		c.HTML(http.StatusBadRequest, "post.html", gin.H{
			"error": "Invalid post ID",
		})
		return
	}

	// Get post from database
	post, err := models.GetPostByID(h.db, uint(id))
	if err != nil {
		if err == gorm.ErrRecordNotFound {
			log.Printf("Post not found: ID %d", id)
			c.HTML(http.StatusNotFound, "post.html", gin.H{
				"error": "Post not found",
			})
			return
		}
		log.Printf("Error getting post ID %d: %v", id, err)
		c.HTML(http.StatusInternalServerError, "post.html", gin.H{
			"error": "Failed to load post",
		})
		return
	}

	// Check if user is logged in
	userID, exists := c.Get("user_id")
	var isLoggedIn bool
	var username string
	var canEdit bool
	
	if exists {
		isLoggedIn = true
		if uname, ok := c.Get("username"); ok {
			username = uname.(string)
		}
		// Safe type assertion - Fixed the main issue here
		if userIDVal, ok := userID.(uint); ok {
			canEdit = userIDVal == post.UserID
		} else {
			log.Printf("Warning: userID is not uint type, got %T", userID)
		}
	}

	// Render the post page
	c.HTML(http.StatusOK, "post.html", gin.H{
		"title":      post.Title,
		"post":       post,
		"isLoggedIn": isLoggedIn,
		"username":   username,
		"canEdit":    canEdit,
	})
}
