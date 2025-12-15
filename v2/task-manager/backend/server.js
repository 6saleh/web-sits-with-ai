require('dotenv').config(); // تأكد أن هذا هو أول سطر في الملف

const express = require('express');
const mongoose = require('mongoose');
const User = require('./models/User');
const Team = require('./models/Team');
const Project = require('./models/Project');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const Task = require('./models/Task');
const protect = require('./middleware/auth');
const cors = require('cors');

// Load environment variables
const MONGODB_URI = process.env.MONGODB_URI;
const JWT_SECRET = process.env.JWT_SECRET; // الآن سيكون متاحًا بشكل صحيح

// Initialize the Express app
const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(express.json());
app.use(cors());

// Connect to MongoDB
mongoose.connect(MONGODB_URI)
    .then(() => console.log('MongoDB connected successfully'))
    .catch(err => console.error('MongoDB connection error:', err));

// Basic route
app.get('/', (req, res) => {
    res.send('Backend is running!');
});

// --- Authentication Routes ---

// Register User
app.post('/api/auth/register', async (req, res) => {
    const { username, email, password } = req.body;
    try {
        const userExists = await User.findOne({ email });
        if (userExists) {
            return res.status(400).json({ message: 'User already exists' });
        }

        const user = await User.create({
            username,
            email,
            password,
        });

        const token = jwt.sign({ id: user._id }, JWT_SECRET, { expiresIn: '1h' });

        res.status(201).json({
            _id: user._id,
            username: user.username,
            email: user.email,
            token,
        });
    } catch (error) {
        console.error('Register error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// Login User
app.post('/api/auth/login', async (req, res) => {
    const { email, password } = req.body;
    try {
        const user = await User.findOne({ email });
        if (user && (await user.matchPassword(password))) {
            const token = jwt.sign({ id: user._id }, JWT_SECRET, { expiresIn: '1d' });
            res.json({
                _id: user._id,
                username: user.username,
                email: user.email,
                token,
            });
        } else {
            res.status(401).json({ message: 'Invalid email or password' });
        }
    } catch (error) {
        console.error('Login error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// --- Team Routes ---

// Create a new team
app.post('/api/teams', protect, async (req, res) => {
    const { name } = req.body;
    try {
        const newTeam = new Team({
            name,
            owner: req.user.id,
            members: [req.user.id],
        });
        const createdTeam = await newTeam.save();
        res.status(201).json(createdTeam);
    } catch (error) {
        console.error('Create team error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// Get teams for the logged-in user
app.get('/api/teams', protect, async (req, res) => {
    try {
        const teams = await Team.find({ members: req.user.id }).populate('members', 'username');
        res.json(teams);
    } catch (error) {
        console.error('Get teams error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// Add a member to a team (by team ID and member email)
app.put('/api/teams/:id/add-member', protect, async (req, res) => {
    const { email } = req.body;
    try {
        const team = await Team.findById(req.params.id);
        const userToAdd = await User.findOne({ email });

        if (!team || !userToAdd) {
            return res.status(404).json({ message: 'Team or user not found' });
        }

        if (team.members.includes(userToAdd._id)) {
            return res.status(400).json({ message: 'User is already a member' });
        }

        team.members.push(userToAdd._id);
        const updatedTeam = await team.save();
        res.json(updatedTeam);
    } catch (error) {
        console.error('Add member error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// --- Project Routes ---

// Create a new project for a team
app.post('/api/projects', protect, async (req, res) => {
    const { name, description, teamId } = req.body;
    try {
        const team = await Team.findById(teamId);
        if (!team || !team.members.includes(req.user.id)) {
            return res.status(401).json({ message: 'Not authorized to create a project for this team' });
        }

        const newProject = new Project({
            name,
            description,
            team: teamId,
            owner: req.user.id,
        });
        const createdProject = await newProject.save();
        res.status(201).json(createdProject);
    } catch (error) {
        console.error('Create project error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// Get all projects for a specific team
app.get('/api/projects/:teamId', protect, async (req, res) => {
    try {
        const team = await Team.findById(req.params.teamId);
        if (!team || !team.members.includes(req.user.id)) {
            return res.status(401).json({ message: 'Not authorized to view projects for this team' });
        }

        const projects = await Project.find({ team: req.params.teamId });
        res.json(projects);
    } catch (error) {
        console.error('Get projects error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// --- Task Routes (Updated) ---

// Get all tasks for a specific project
app.get('/api/tasks/:projectId', protect, async (req, res) => {
    try {
        const project = await Project.findById(req.params.projectId);
        const team = await Team.findById(project.team);
        if (!team.members.includes(req.user.id)) {
            return res.status(401).json({ message: 'Not authorized to view tasks for this project' });
        }

        const tasks = await Task.find({ project: req.params.projectId }).populate('assignedTo', 'username');
        res.json(tasks);
    } catch (error) {
        console.error('Get tasks error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// Create a new task for a project
app.post('/api/tasks/:projectId', protect, async (req, res) => {
    const { title, description, status, assignedTo } = req.body;
    try {
        const project = await Project.findById(req.params.projectId);
        const team = await Team.findById(project.team);
        if (!team.members.includes(req.user.id)) {
            return res.status(401).json({ message: 'Not authorized to create a task for this project' });
        }

        const newTask = new Task({
            title,
            description,
            status,
            project: req.params.projectId,
            assignedTo: assignedTo || req.user.id, // Assign to the current user if not specified
        });
        const createdTask = await newTask.save();
        res.status(201).json(createdTask);
    } catch (error) {
        console.error('Create task error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// Update an existing task
app.put('/api/tasks/:id', protect, async (req, res) => {
    const { title, description, status, assignedTo } = req.body;
    try {
        const task = await Task.findById(req.params.id);
        const project = await Project.findById(task.project);
        const team = await Team.findById(project.team);

        if (!team.members.includes(req.user.id)) {
            return res.status(401).json({ message: 'Not authorized to update this task' });
        }
        
        task.title = title || task.title;
        task.description = description || task.description;
        task.status = status || task.status;
        task.assignedTo = assignedTo || task.assignedTo;

        const updatedTask = await task.save();
        res.json(updatedTask);
    } catch (error) {
        console.error('Update task error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});

// Delete a task
app.delete('/api/tasks/:id', protect, async (req, res) => {
    try {
        const task = await Task.findById(req.params.id);
        const project = await Project.findById(task.project);
        const team = await Team.findById(project.team);

        if (!team.members.includes(req.user.id)) {
            return res.status(401).json({ message: 'Not authorized to delete this task' });
        }

        await task.deleteOne();
        res.json({ message: 'Task removed' });
    } catch (error) {
        console.error('Delete task error:', error); // سجل الخطأ
        res.status(500).json({ message: 'Server error' });
    }
});


app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});
