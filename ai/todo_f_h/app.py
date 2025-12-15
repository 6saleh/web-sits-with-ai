from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
from datetime import datetime

app = Flask(__name__)

# In-memory storage for todos (replace with database in production)
todos = [
    {"id": 1, "task": "Learn Flask", "completed": False, "created_at": datetime.now()},
    {"id": 2, "task": "Learn HTMX", "completed": False, "created_at": datetime.now()},
    {"id": 3, "task": "Build a Todo App", "completed": False, "created_at": datetime.now()},
]

@app.route('/')
def index():
    return render_template('index.html', todos=todos)

@app.route('/todos', methods=['POST'])
def add_todo():
    data = request.form
    if not data.get('task'):
        return jsonify({"error": "Task is required"}), 400
    
    new_todo = {
        "id": len(todos) + 1,
        "task": data['task'],
        "completed": False,
        "created_at": datetime.now()
    }
    todos.append(new_todo)
    
    if request.headers.get('HX-Request'):
        return render_template('todo_item.html', todo=new_todo)
    return redirect(url_for('index'))

@app.route('/todos/<int:todo_id>/toggle', methods=['POST'])
def toggle_todo(todo_id):
    todo = next((t for t in todos if t['id'] == todo_id), None)
    if not todo:
        return jsonify({"error": "Todo not found"}), 404
    
    todo['completed'] = not todo['completed']
    
    if request.headers.get('HX-Request'):
        return render_template('todo_item.html', todo=todo)
    return redirect(url_for('index'))

@app.route('/todos/<int:todo_id>/delete', methods=['DELETE'])
def delete_todo(todo_id):
    global todos
    todos = [t for t in todos if t['id'] != todo_id]
    
    if request.headers.get('HX-Request'):
        return ""
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
