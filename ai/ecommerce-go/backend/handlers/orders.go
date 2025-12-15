package handlers

import (
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"github.com/yourusername/ecommerce/database"
	"github.com/yourusername/ecommerce/models"
)

func CreateOrder(c *gin.Context) {
	userID := c.GetInt("user_id")
	var orderInput models.CreateOrder
	if err := c.ShouldBindJSON(&orderInput); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	// Begin transaction
	tx, err := database.DB.Begin()
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Could not start transaction"})
		return
	}

	// Calculate total and check stock
	var total float64
	for _, item := range orderInput.Items {
		var product models.Product
		err := tx.QueryRow("SELECT id, price, stock FROM products WHERE id = ? FOR UPDATE", item.ProductID).
			Scan(&product.ID, &product.Price, &product.Stock)
		if err != nil {
			tx.Rollback()
			c.JSON(http.StatusBadRequest, gin.H{"error": "Product not found"})
			return
		}

		if product.Stock < item.Quantity {
			tx.Rollback()
			c.JSON(http.StatusBadRequest, gin.H{"error": "Not enough stock for product " + strconv.Itoa(product.ID)})
			return
		}

		total += product.Price * float64(item.Quantity)
	}

	// Create order
	result, err := tx.Exec("INSERT INTO orders (user_id, total) VALUES (?, ?)", userID, total)
	if err != nil {
		tx.Rollback()
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Could not create order"})
		return
	}

	orderID, _ := result.LastInsertId()

	// Create order items and update stock
	for _, item := range orderInput.Items {
		var product models.Product
		err := tx.QueryRow("SELECT id, price FROM products WHERE id = ?", item.ProductID).
			Scan(&product.ID, &product.Price)
		if err != nil {
			tx.Rollback()
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Product not found"})
			return
		}

		_, err = tx.Exec("INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
			orderID, product.ID, item.Quantity, product.Price)
		if err != nil {
			tx.Rollback()
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Could not create order item"})
			return
		}

		_, err = tx.Exec("UPDATE products SET stock = stock - ? WHERE id = ?", item.Quantity, product.ID)
		if err != nil {
			tx.Rollback()
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Could not update product stock"})
			return
		}
	}

	// Commit transaction
	if err := tx.Commit(); err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": "Could not commit transaction"})
		return
	}

	c.JSON(http.StatusCreated, gin.H{"message": "Order created", "order_id": orderID})
}

func GetUserOrders(c *gin.Context) {
	userID := c.GetInt("user_id")

	rows, err := database.DB.Query("SELECT id, user_id, total, status, created_at FROM orders WHERE user_id = ?", userID)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
		return
	}
	defer rows.Close()

	var orders []models.Order
	for rows.Next() {
		var o models.Order
		if err := rows.Scan(&o.ID, &o.UserID, &o.Total, &o.Status, &o.CreatedAt); err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
			return
		}
		orders = append(orders, o)
	}

	// Get order items for each order
	for i, order := range orders {
		itemRows, err := database.DB.Query("SELECT id, order_id, product_id, quantity, price FROM order_items WHERE order_id = ?", order.ID)
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
			return
		}
		defer itemRows.Close()

		var items []models.OrderItem
		for itemRows.Next() {
			var item models.OrderItem
			if err := itemRows.Scan(&item.ID, &item.OrderID, &item.ProductID, &item.Quantity, &item.Price); err != nil {
				c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
				return
			}
			items = append(items, item)
		}
		orders[i].Items = items
	}

	c.JSON(http.StatusOK, orders)
}
