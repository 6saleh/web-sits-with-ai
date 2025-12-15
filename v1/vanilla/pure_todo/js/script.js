
        class TodoApp {
            constructor() {
                this.todos = this.loadTodos();
                this.currentFilter = 'all';
                this.init();
            }

            init() {
                this.bindEvents();
                this.render();
            }

            bindEvents() {
                const addBtn = document.getElementById('addBtn');
                const todoInput = document.getElementById('todoInput');
                const filterBtns = document.querySelectorAll('.filter-btn');
                const clearCompleted = document.getElementById('clearCompleted');

                addBtn.addEventListener('click', () => this.addTodo());
                todoInput.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') this.addTodo();
                });

                filterBtns.forEach(btn => {
                    btn.addEventListener('click', (e) => {
                        this.setFilter(e.target.dataset.filter);
                    });
                });

                clearCompleted.addEventListener('click', () => this.clearCompleted());
            }

            addTodo() {
                const input = document.getElementById('todoInput');
                const text = input.value.trim();

                if (text === '') {
                    input.focus();
                    return;
                }

                const todo = {
                    id: Date.now(),
                    text: text,
                    completed: false,
                    createdAt: new Date().toISOString()
                };

                this.todos.unshift(todo);
                input.value = '';
                this.saveTodos();
                this.render();
                input.focus();
            }

            toggleTodo(id) {
                const todo = this.todos.find(t => t.id === id);
                if (todo) {
                    todo.completed = !todo.completed;
                    this.saveTodos();
                    this.render();
                }
            }

            deleteTodo(id) {
                this.todos = this.todos.filter(t => t.id !== id);
                this.saveTodos();
                this.render();
            }

            setFilter(filter) {
                this.currentFilter = filter;
                
                document.querySelectorAll('.filter-btn').forEach(btn => {
                    btn.classList.remove('active');
                });
                
                document.querySelector(`[data-filter="${filter}"]`).classList.add('active');
                this.render();
            }

            clearCompleted() {
                this.todos = this.todos.filter(t => !t.completed);
                this.saveTodos();
                this.render();
            }

            getFilteredTodos() {
                switch (this.currentFilter) {
                    case 'active':
                        return this.todos.filter(t => !t.completed);
                    case 'completed':
                        return this.todos.filter(t => t.completed);
                    default:
                        return this.todos;
                }
            }

            render() {
                const todoList = document.getElementById('todoList');
                const stats = document.getElementById('stats');
                const clearCompleted = document.getElementById('clearCompleted');
                
                const filteredTodos = this.getFilteredTodos();
                const activeTodos = this.todos.filter(t => !t.completed).length;
                const completedTodos = this.todos.filter(t => t.completed).length;

                // Clear list
                todoList.innerHTML = '';

                // Render todos
                if (filteredTodos.length === 0) {
                    const emptyState = document.createElement('div');
                    emptyState.className = 'empty-state';
                    emptyState.textContent = this.currentFilter === 'all' 
                        ? 'No tasks yet. Add one above!' 
                        : `No ${this.currentFilter} tasks.`;
                    todoList.appendChild(emptyState);
                } else {
                    filteredTodos.forEach(todo => {
                        const li = document.createElement('li');
                        li.className = `todo-item ${todo.completed ? 'completed' : ''}`;
                        
                        li.innerHTML = `
                            <div class="todo-checkbox ${todo.completed ? 'checked' : ''}" data-id="${todo.id}"></div>
                            <span class="todo-text">${this.escapeHtml(todo.text)}</span>
                            <button class="delete-btn" data-id="${todo.id}">×</button>
                        `;

                        todoList.appendChild(li);
                    });
                }

                // Update stats
                stats.textContent = `${activeTodos} task${activeTodos !== 1 ? 's' : ''} remaining`;

                // Show/hide clear completed button
                clearCompleted.style.display = completedTodos > 0 ? 'block' : 'none';

                // Bind events for todo items
                this.bindTodoEvents();
            }

            bindTodoEvents() {
                const checkboxes = document.querySelectorAll('.todo-checkbox');
                const deleteBtns = document.querySelectorAll('.delete-btn');

                checkboxes.forEach(checkbox => {
                    checkbox.addEventListener('click', (e) => {
                        this.toggleTodo(parseInt(e.target.dataset.id));
                    });
                });

                deleteBtns.forEach(btn => {
                    btn.addEventListener('click', (e) => {
                        this.deleteTodo(parseInt(e.target.dataset.id));
                    });
                });
            }

            escapeHtml(text) {
                const div = document.createElement('div');
                div.textContent = text;
                return div.innerHTML;
            }

            saveTodos() {
                // Using JavaScript variables instead of localStorage for Claude.ai compatibility
                this.savedTodos = [...this.todos];
            }

            loadTodos() {
                // Return empty array since we can't use localStorage in Claude.ai
                return this.savedTodos || [];
            }
        }

        // Initialize the app when the page loads
        document.addEventListener('DOMContentLoaded', () => {
            new TodoApp();
        });
