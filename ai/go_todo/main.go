package main

import (
	"fmt"
	"html/template"
	"log"
	"net/http"
	"strconv"
	"time"
)

type Todo struct {
	ID        int
	Text      string
	Completed bool
	CreatedAt time.Time
}

var todos []Todo
var nextID = 1

const htmlTemplate = `
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Project Todo</title>
    <script src="https://unpkg.com/htmx.org@1.9.10"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 2rem;
            color: #2d3748;
        }

        .container {
            max-width: 800px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            box-shadow: 0 25px 50px rgba(0, 0, 0, 0.15);
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .header {
            background: linear-gradient(135deg, #4f46e5, #7c3aed);
            padding: 2rem;
            text-align: center;
            position: relative;
            overflow: hidden;
        }

        .header::before {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px);
            background-size: 30px 30px;
            animation: float 20s ease-in-out infinite;
        }

        @keyframes float {
            0%, 100% { transform: translate(0, 0) rotate(0deg); }
            50% { transform: translate(-20px, -20px) rotate(180deg); }
        }

        .header h1 {
            color: white;
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            position: relative;
            z-index: 1;
        }

        .header p {
            color: rgba(255, 255, 255, 0.8);
            font-size: 1.1rem;
            position: relative;
            z-index: 1;
        }

        .add-todo {
            padding: 2rem;
            background: white;
            border-bottom: 1px solid #e2e8f0;
        }

        .add-form {
            display: flex;
            gap: 1rem;
            align-items: center;
        }

        .add-input {
            flex: 1;
            padding: 1rem 1.5rem;
            border: 2px solid #e2e8f0;
            border-radius: 12px;
            font-size: 1rem;
            transition: all 0.3s ease;
            background: #f8fafc;
        }

        .add-input:focus {
            outline: none;
            border-color: #4f46e5;
            background: white;
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
            transform: translateY(-1px);
        }

        .add-btn {
            padding: 1rem 2rem;
            background: linear-gradient(135deg, #4f46e5, #7c3aed);
            color: white;
            border: none;
            border-radius: 12px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(79, 70, 229, 0.3);
        }

        .add-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(79, 70, 229, 0.4);
        }

        .add-btn:active {
            transform: translateY(0);
        }

        .todos-container {
            max-height: 500px;
            overflow-y: auto;
        }

        .todos-container::-webkit-scrollbar {
            width: 6px;
        }

        .todos-container::-webkit-scrollbar-track {
            background: #f1f5f9;
        }

        .todos-container::-webkit-scrollbar-thumb {
            background: #cbd5e1;
            border-radius: 3px;
        }

        .todo-item {
            display: flex;
            align-items: center;
            padding: 1.5rem 2rem;
            border-bottom: 1px solid #e2e8f0;
            background: white;
            transition: all 0.3s ease;
            animation: slideIn 0.3s ease-out;
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateX(-20px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }

        .todo-item:hover {
            background: #f8fafc;
            transform: translateX(4px);
        }

        .todo-item.completed {
            background: #f0fdf4;
            border-left: 4px solid #22c55e;
        }

        .todo-checkbox {
            width: 20px;
            height: 20px;
            margin-right: 1rem;
            accent-color: #4f46e5;
            cursor: pointer;
            transform: scale(1.2);
        }

        .todo-text {
            flex: 1;
            font-size: 1rem;
            transition: all 0.3s ease;
        }

        .todo-text.completed {
            text-decoration: line-through;
            color: #64748b;
        }

        .todo-date {
            font-size: 0.875rem;
            color: #64748b;
            margin-right: 1rem;
        }

        .delete-btn {
            background: #ef4444;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1rem;
            font-size: 0.875rem;
            cursor: pointer;
            transition: all 0.3s ease;
            opacity: 0.7;
        }

        .delete-btn:hover {
            opacity: 1;
            transform: scale(1.05);
            box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
        }

        .empty-state {
            text-align: center;
            padding: 4rem 2rem;
            color: #64748b;
        }

        .empty-state svg {
            width: 80px;
            height: 80px;
            margin-bottom: 1rem;
            opacity: 0.5;
        }

        .stats {
            padding: 1.5rem 2rem;
            background: #f8fafc;
            border-top: 1px solid #e2e8f0;
            display: flex;
            justify-content: space-between;
            font-size: 0.875rem;
            color: #64748b;
        }

        .htmx-indicator {
            opacity: 0;
            transition: opacity 0.3s ease;
        }

        .htmx-request .htmx-indicator {
            opacity: 1;
        }

        .loading-spinner {
            display: inline-block;
            width: 16px;
            height: 16px;
            border: 2px solid #e2e8f0;
            border-radius: 50%;
            border-top-color: #4f46e5;
            animation: spin 1s ease-in-out infinite;
            margin-left: 0.5rem;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        @media (max-width: 640px) {
            body {
                padding: 1rem;
            }
            
            .header h1 {
                font-size: 2rem;
            }
            
            .add-form {
                flex-direction: column;
            }
            
            .add-btn {
                width: 100%;
            }
            
            .todo-item {
                padding: 1rem;
            }
            
            .stats {
                flex-direction: column;
                gap: 0.5rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Project Todo</h1>
            <p>Stay organized and get things done</p>
        </div>
        
        <div class="add-todo">
            <form hx-post="/add" hx-target="#todos-list" hx-swap="innerHTML" class="add-form">
                <input type="text" name="text" placeholder="What needs to be done?" class="add-input" required>
                <button type="submit" class="add-btn">
                    Add Task
                    <div class="htmx-indicator loading-spinner"></div>
                </button>
            </form>
        </div>
        
        <div class="todos-container">
            <div id="todos-list">
                {{template "todos" .}}
            </div>
        </div>
        
        <div class="stats">
            <span id="total-count">Total: {{len .}} tasks</span>
            <span id="completed-count">Completed: {{.CompletedCount}} tasks</span>
        </div>
    </div>
</body>
</html>

{{define "todos"}}
{{if .}}
    {{range .}}
    <div class="todo-item {{if .Completed}}completed{{end}}">
        <input type="checkbox" class="todo-checkbox" {{if .Completed}}checked{{end}}
               hx-post="/toggle/{{.ID}}" hx-target="#todos-list" hx-swap="innerHTML">
        <span class="todo-text {{if .Completed}}completed{{end}}">{{.Text}}</span>
        <span class="todo-date">{{.CreatedAt.Format "Jan 2, 15:04"}}</span>
        <button class="delete-btn" hx-delete="/delete/{{.ID}}" hx-target="#todos-list" hx-swap="innerHTML"
                hx-confirm="Are you sure you want to delete this task?">
            Delete
        </button>
    </div>
    {{end}}
{{else}}
<div class="empty-state">
    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
              d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
    </svg>
    <h3>No tasks yet</h3>
    <p>Add your first task above to get started!</p>
</div>
{{end}}
{{end}}
`

type PageData struct {
	Todos          []Todo
	CompletedCount int
}

func (p PageData) Len() int {
	return len(p.Todos)
}

var tmpl *template.Template

func init() {
	var err error
	tmpl, err = template.New("index").Parse(htmlTemplate)
	if err != nil {
		log.Fatal(err)
	}
}

func getCompletedCount() int {
	count := 0
	for _, todo := range todos {
		if todo.Completed {
			count++
		}
	}
	return count
}

func indexHandler(w http.ResponseWriter, r *http.Request) {
	data := PageData{
		Todos:          todos,
		CompletedCount: getCompletedCount(),
	}
	tmpl.Execute(w, data)
}

func addHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != "POST" {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	text := r.FormValue("text")
	if text == "" {
		http.Error(w, "Text is required", http.StatusBadRequest)
		return
	}

	todo := Todo{
		ID:        nextID,
		Text:      text,
		Completed: false,
		CreatedAt: time.Now(),
	}
	todos = append(todos, todo)
	nextID++

	// Return updated todos list
	tmpl.ExecuteTemplate(w, "todos", todos)
}

func toggleHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != "POST" {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	idStr := r.URL.Path[len("/toggle/"):]
	id, err := strconv.Atoi(idStr)
	if err != nil {
		http.Error(w, "Invalid ID", http.StatusBadRequest)
		return
	}

	for i := range todos {
		if todos[i].ID == id {
			todos[i].Completed = !todos[i].Completed
			break
		}
	}

	tmpl.ExecuteTemplate(w, "todos", todos)
}

func deleteHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != "DELETE" {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	idStr := r.URL.Path[len("/delete/"):]
	id, err := strconv.Atoi(idStr)
	if err != nil {
		http.Error(w, "Invalid ID", http.StatusBadRequest)
		return
	}

	for i, todo := range todos {
		if todo.ID == id {
			todos = append(todos[:i], todos[i+1:]...)
			break
		}
	}

	tmpl.ExecuteTemplate(w, "todos", todos)
}

func main() {
	http.HandleFunc("/", indexHandler)
	http.HandleFunc("/add", addHandler)
	http.HandleFunc("/toggle/", toggleHandler)
	http.HandleFunc("/delete/", deleteHandler)

	fmt.Println("Server starting on http://localhost:8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
