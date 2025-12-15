from flask import Flask, render_template, request, jsonify
from datetime import datetime
import uuid

app = Flask(__name__)

# In-memory storage for todos (use a database in production)
todos = [
    {
        'id': str(uuid.uuid4()),
        'text': 'Learn Flask',
        'completed': True,
        'created_at': datetime.now()
    },
    {
        'id': str(uuid.uuid4()),
        'text': 'Master HTMX',
        'completed': False,
        'created_at': datetime.now()
    },
    {
        'id': str(uuid.uuid4()),
        'text': 'Build awesome web apps',
        'completed': False,
        'created_at': datetime.now()
    }
]

@app.route('/')
def index():
    return render_template('index.html', todos=todos)

@app.route('/add-todo', methods=['POST'])
def add_todo():
    text = request.form.get('todo_text', '').strip()
    if text:
        new_todo = {
            'id': str(uuid.uuid4()),
            'text': text,
            'completed': False,
            'created_at': datetime.now()
        }
        todos.append(new_todo)
        return render_template('todo_item.html', todo=new_todo)
    return '', 400

@app.route('/toggle-todo/<todo_id>', methods=['POST'])
def toggle_todo(todo_id):
    todo = next((t for t in todos if t['id'] == todo_id), None)
    if todo:
        todo['completed'] = not todo['completed']
        return render_template('todo_item.html', todo=todo)
    return '', 404

@app.route('/delete-todo/<todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    global todos
    todos = [t for t in todos if t['id'] != todo_id]
    return '', 200

@app.route('/edit-todo/<todo_id>', methods=['GET'])
def edit_todo(todo_id):
    todo = next((t for t in todos if t['id'] == todo_id), None)
    if todo:
        return render_template('todo_edit.html', todo=todo)
    return '', 404

@app.route('/update-todo/<todo_id>', methods=['POST'])
def update_todo(todo_id):
    todo = next((t for t in todos if t['id'] == todo_id), None)
    if todo:
        new_text = request.form.get('todo_text', '').strip()
        if new_text:
            todo['text'] = new_text
            return render_template('todo_item.html', todo=todo)
    return '', 400

@app.route('/cancel-edit/<todo_id>', methods=['GET'])
def cancel_edit(todo_id):
    todo = next((t for t in todos if t['id'] == todo_id), None)
    if todo:
        return render_template('todo_item.html', todo=todo)
    return '', 404

@app.route('/todo-stats')
def todo_stats():
    total = len(todos)
    completed = sum(1 for t in todos if t['completed'])
    pending = total - completed
    return render_template('stats.html', total=total, completed=completed, pending=pending)

if __name__ == '__main__':
    app.run(debug=True)
