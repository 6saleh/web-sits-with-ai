import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Tasks = ({ token, onLogout }) => {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [editingTask, setEditingTask] = useState(null);

  const api = axios.create({
    baseURL: 'http://localhost:5000/api/tasks',
    headers: {
      'x-auth-token': token,
    },
  });

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const response = await api.get('/');
      setTasks(response.data);
    } catch (error) {
      console.error('Failed to fetch tasks:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingTask) {
        await api.put(`/${editingTask._id}`, { title, description });
      } else {
        await api.post('/', { title, description });
      }
      setTitle('');
      setDescription('');
      setEditingTask(null);
      fetchTasks();
    } catch (error) {
      console.error('Failed to save task:', error);
    }
  };

  const handleEdit = (task) => {
    setTitle(task.title);
    setDescription(task.description);
    setEditingTask(task);
  };

  const handleDelete = async (id) => {
    try {
      await api.delete(`/${id}`);
      fetchTasks();
    } catch (error) {
      console.error('Failed to delete task:', error);
    }
  };

  return (
    <div>
      <h2>Your Tasks</h2>
      <button onClick={onLogout}>Logout</button>

      <form onSubmit={handleSubmit}>
        <h3>{editingTask ? 'Edit Task' : 'Add New Task'}</h3>
        <input
          type="text"
          placeholder="Task Title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          required
        />
        <textarea
          placeholder="Task Description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        ></textarea>
        <button type="submit">{editingTask ? 'Update' : 'Add Task'}</button>
      </form>

      <ul>
        {tasks.map((task) => (
          <li key={task._id}>
            <div>
              <h4>{task.title}</h4>
              <p>{task.description}</p>
            </div>
            <div>
              <button onClick={() => handleEdit(task)}>Edit</button>
              <button onClick={() => handleDelete(task._id)}>Delete</button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default Tasks;
