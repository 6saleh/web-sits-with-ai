const express = require('express');
const path = require('path');
const app = express();
const PORT = process.env.PORT || 3000;

// Set Pug as template engine
app.set('view engine', 'pug');
app.set('views', path.join(__dirname, 'views'));

// Middleware
app.use(express.static(path.join(__dirname, 'public')));
app.use(express.urlencoded({ extended: true }));
app.use(express.json());

// Sample blog posts data (in production, use a database)
let blogPosts = [
  {
    id: 1,
    title: "Getting Started with Node.js",
    content: "Node.js is a powerful JavaScript runtime built on Chrome's V8 JavaScript engine. It allows you to build scalable network applications using JavaScript on the server side.",
    author: "John Doe",
    date: "2024-01-15",
    excerpt: "Learn the basics of Node.js and how to get started with server-side JavaScript development."
  },
  {
    id: 2,
    title: "Introduction to Pug Template Engine",
    content: "Pug is a clean, whitespace-sensitive syntax for writing HTML. It's a template engine that compiles to HTML and has a number of useful features.",
    author: "Jane Smith",
    date: "2024-01-10",
    excerpt: "Discover how Pug can simplify your HTML templating with its elegant syntax."
  },
  {
    id: 3,
    title: "Building Web Applications with Express",
    content: "Express.js is a minimal and flexible Node.js web application framework that provides a robust set of features for web and mobile applications.",
    author: "Mike Johnson",
    date: "2024-01-05",
    excerpt: "Learn how to build robust web applications using the Express.js framework."
  }
];

// Routes
app.get('/', (req, res) => {
  // Sort posts by date (newest first)
  const sortedPosts = blogPosts.sort((a, b) => new Date(b.date) - new Date(a.date));
  res.render('index', { 
    title: 'My Project Blog',
    posts: sortedPosts 
  });
});

app.get('/create', (req, res) => {
  res.render('create', { title: 'Create New Post' });
});

app.post('/create', (req, res) => {
  const { title, content, author, excerpt } = req.body;
  
  // Validation
  if (!title || !content || !author) {
    return res.render('create', { 
      title: 'Create New Post',
      error: 'Please fill in all required fields (title, content, author)',
      formData: req.body
    });
  }
  
  // Generate new post ID
  const newId = Math.max(...blogPosts.map(p => p.id), 0) + 1;
  
  // Create new post
  const newPost = {
    id: newId,
    title: title.trim(),
    content: content.trim(),
    author: author.trim(),
    date: new Date().toISOString().split('T')[0], // YYYY-MM-DD format
    excerpt: excerpt ? excerpt.trim() : content.trim().substring(0, 150) + '...'
  };
  
  // Add to posts array
  blogPosts.unshift(newPost); // Add to beginning for newest first
  
  // Redirect to the new post
  res.redirect(`/post/${newId}`);
});

app.get('/post/:id', (req, res) => {
  const postId = parseInt(req.params.id);
  const post = blogPosts.find(p => p.id === postId);
  
  if (!post) {
    return res.status(404).render('404', { title: 'Post Not Found' });
  }
  
  res.render('post', { 
    title: post.title,
    post: post 
  });
});

app.get('/about', (req, res) => {
  res.render('about', { title: 'About Us' });
});

// 404 handler
app.use((req, res) => {
  res.status(404).render('404', { title: 'Page Not Found' });
});

app.listen(PORT, () => {
  console.log(`Server running on http://localhost:${PORT}`);
});
