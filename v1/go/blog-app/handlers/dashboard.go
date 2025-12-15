// handlers/dashboard.go - Dashboard handlers for authenticated users
package handlers

import (
	"blog-app/models"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"gorm.io/gorm"
)

// DashboardHandler handles dashboard-related requests
type DashboardHandler struct {
	db *gorm.DB
}

// NewDashboardHandler creates a new DashboardHandler
func NewDashboardHandler(db *gorm.DB) *DashboardHandler {
	return &DashboardHandler{db: db}
}

// Dashboard displays the user's dashboard with their posts
func (h *DashboardHandler) Dashboard(c *gin.Context) {
	// Get user ID from context (set by auth middleware)
	userID, exists := c.Get("user_id")
	if !exists {
		c.Redirect(http.StatusFound, "/login")
		return
	}

	username, _ := c.Get("username")

	// Get user's posts
	posts, err := models.GetPostsByUserID(h.db, userID.(uint))
	if err != nil {
		c.HTML(http.StatusInternalServerError, "dashboard.html", gin.H{
			"error": "Failed to load your posts",
		})
		return
	}

	// Render dashboard
	c.HTML(http.StatusOK, "dashboard.html", gin.H{
		"title":    "Dashboard",
		"username": username,
		"posts":    posts,
	})
}

// CreatePostPage displays the create post form
func (h *DashboardHandler) CreatePostPage(c *gin.Context) {
	username, _ := c.Get("username")
	
	c.HTML(http.StatusOK, "create_post.html", gin.H{
		"title":    "Create New Post",
		"username": username,
	})
}

// CreatePost handles creating a new blog post
func (h *DashboardHandler) CreatePost(c *gin.Context) {
	// Get user ID from context
	userID, exists := c.Get("user_id")
	if !exists {
		c.Redirect(http.StatusFound, "/login")
		return
	}

	username, _ := c.Get("username")

	var postData struct {
		Title   string `form:"title" binding:"required"`
		Content string `form:"content" binding:"required"`
	}

	// Bind form data
	if err := c.ShouldBind(&postData); err != nil {
		c.HTML(http.StatusBadRequest, "create_post.html", gin.H{
			"error":    "Please provide both title and content",
			"username": username,
		})
		return
	}

	// Create the post
	_, err := models.CreatePost(h.db, postData.Title, postData.Content, userID.(uint))
	if err != nil {
		c.HTML(http.StatusInternalServerError, "create_post.html", gin.H{
			"error":    "Failed to create post",
			"username": username,
		})
		return
	}

	// Redirect to dashboard
	c.Redirect(http.StatusFound, "/dashboard")
}

// EditPostPage displays the edit post form
func (h *DashboardHandler) EditPostPage(c *gin.Context) {
	userID, exists := c.Get("user_id")
	if !exists {
		c.Redirect(http.StatusFound, "/login")
		return
	}

	username, _ := c.Get("username")

	// Get post ID from URL
	idStr := c.Param("id")
	id, err := strconv.ParseUint(idStr, 10, 32)
	if err != nil {
		c.HTML(http.StatusBadRequest, "edit_post.html", gin.H{
			"error":    "Invalid post ID",
			"username": username,
		})
		return
	}

	// Get the post
	post, err := models.GetPostByID(h.db, uint(id))
	if err != nil {
		c.HTML(http.StatusNotFound, "edit_post.html", gin.H{
			"error":    "Post not found",
			"username": username,
		})
		return
	}

	// Check if user owns the post
	if post.UserID != userID.(uint) {
		c.HTML(http.StatusForbidden, "edit_post.html", gin.H{
			"error":    "You can only edit your own posts",
			"username": username,
		})
		return
	}

	// Render edit form
	c.HTML(http.StatusOK, "edit_post.html", gin.H{
		"title":    "Edit Post",
		"post":     post,
		"username": username,
	})
}

// EditPost handles updating an existing blog post
func (h *DashboardHandler) EditPost(c *gin.Context) {
	userID, exists := c.Get("user_id")
	if !exists {
		c.Redirect(http.StatusFound, "/login")
		return
	}

	username, _ := c.Get("username")

	// Get post ID from URL
	idStr := c.Param("id")
	id, err := strconv.ParseUint(idStr, 10, 32)
	if err != nil {
		c.HTML(http.StatusBadRequest, "edit_post.html", gin.H{
			"error":    "Invalid post ID",
			"username": username,
		})
		return
	}

	var postData struct {
		Title   string `form:"title" binding:"required"`
		Content string `form:"content" binding:"required"`
	}

	// Bind form data
	if err := c.ShouldBind(&postData); err != nil {
		c.HTML(http.StatusBadRequest, "edit_post.html", gin.H{
			"error":    "Please provide both title and content",
			"username": username,
		})
		return
	}

	// Update the post
	err = models.UpdatePost(h.db, uint(id), postData.Title, postData.Content, userID.(uint))
	if err != nil {
		c.HTML(http.StatusInternalServerError, "edit_post.html", gin.H{
			"error":    "Failed to update post",
			"username": username,
		})
		return
	}

	// Redirect to dashboard
	c.Redirect(http.StatusFound, "/dashboard")
}

// DeletePost handles deleting a blog post
func (h *DashboardHandler) DeletePost(c *gin.Context) {
	userID, exists := c.Get("user_id")
	if !exists {
		c.Redirect(http.StatusFound, "/login")
		return
	}

	// Get post ID from URL
	idStr := c.Param("id")
	id, err := strconv.ParseUint(idStr, 10, 32)
	if err != nil {
		c.Redirect(http.StatusFound, "/dashboard")
		return
	}

	// Delete the post (only if user owns it)
	err = models.DeletePost(h.db, uint(id), userID.(uint))
	if err != nil {
		c.Redirect(http.StatusFound, "/dashboard")
		return
	}

	// Redirect to dashboard
	c.Redirect(http.StatusFound, "/dashboard")
}
