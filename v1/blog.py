from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import json
import os
from datetime import datetime

# In-memory storage for blog posts
blog_posts = [
    {
        "id": 1,
        "title": "Welcome to My Project Blog",
        "content": "This is my first blog post! I'm excited to share my projects and thoughts here.",
        "date": "2025-01-15",
        "author": "Developer"
    },
    {
        "id": 2,
        "title": "Building a Python Web Server",
        "content": "Today I learned how to create a simple web server using Python's built-in HTTP server module. It's surprisingly straightforward!",
        "date": "2025-01-16", 
        "author": "Developer"
    }
]

class BlogHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.serve_blog_page()
        elif self.path == '/add':
            self.serve_add_post_page()
        elif self.path.startswith('/post/'):
            post_id = int(self.path.split('/')[-1])
            self.serve_single_post(post_id)
        else:
            self.send_error(404)
    
    def do_POST(self):
        if self.path == '/add':
            self.handle_add_post()
        else:
            self.send_error(404)
    
    def serve_blog_page(self):
        html = self.get_blog_html()
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def serve_add_post_page(self):
        html = self.get_add_post_html()
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def serve_single_post(self, post_id):
        post = next((p for p in blog_posts if p['id'] == post_id), None)
        if post:
            html = self.get_single_post_html(post)
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(html.encode())
        else:
            self.send_error(404)
    
    def handle_add_post(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        # Parse form data
        form_data = urllib.parse.parse_qs(post_data)
        title = form_data.get('title', [''])[0]
        content = form_data.get('content', [''])[0]
        author = form_data.get('author', ['Anonymous'])[0]
        
        if title and content:
            new_post = {
                "id": len(blog_posts) + 1,
                "title": title,
                "content": content,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "author": author
            }
            blog_posts.append(new_post)
        
        # Redirect to home page
        self.send_response(302)
        self.send_header('Location', '/')
        self.end_headers()
    
    def get_blog_html(self):
        posts_html = ""
        for post in reversed(blog_posts):  # Show newest first
            posts_html += f"""
            <article class="post">
                <h2><a href="/post/{post['id']}">{post['title']}</a></h2>
                <div class="meta">By {post['author']} on {post['date']}</div>
                <p>{post['content'][:200]}{'...' if len(post['content']) > 200 else ''}</p>
                <a href="/post/{post['id']}" class="read-more">Read More</a>
            </article>
            """
        
        return f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>My Project Blog</title>
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    background-color: #f4f4f4;
                }}
                
                .container {{
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                
                header {{
                    background: #2c3e50;
                    color: white;
                    padding: 1rem 0;
                    margin-bottom: 2rem;
                    text-align: center;
                }}
                
                h1 {{
                    font-size: 2.5rem;
                    margin-bottom: 0.5rem;
                }}
                
                .subtitle {{
                    font-size: 1.2rem;
                    opacity: 0.8;
                }}
                
                nav {{
                    background: #34495e;
                    padding: 1rem 0;
                    text-align: center;
                    margin-bottom: 2rem;
                }}
                
                nav a {{
                    color: white;
                    text-decoration: none;
                    padding: 0.5rem 1rem;
                    margin: 0 0.5rem;
                    border-radius: 4px;
                    transition: background 0.3s;
                }}
                
                nav a:hover {{
                    background: #2c3e50;
                }}
                
                .post {{
                    background: white;
                    padding: 2rem;
                    margin-bottom: 2rem;
                    border-radius: 8px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                }}
                
                .post h2 {{
                    color: #2c3e50;
                    margin-bottom: 0.5rem;
                }}
                
                .post h2 a {{
                    color: inherit;
                    text-decoration: none;
                }}
                
                .post h2 a:hover {{
                    color: #3498db;
                }}
                
                .meta {{
                    color: #666;
                    font-size: 0.9rem;
                    margin-bottom: 1rem;
                }}
                
                .read-more {{
                    color: #3498db;
                    text-decoration: none;
                    font-weight: bold;
                }}
                
                .read-more:hover {{
                    text-decoration: underline;
                }}
                
                footer {{
                    text-align: center;
                    padding: 2rem 0;
                    color: #666;
                }}
            </style>
        </head>
        <body>
            <header>
                <div class="container">
                    <h1>My Project Blog</h1>
                    <p class="subtitle">Sharing projects, code, and insights</p>
                </div>
            </header>
            
            <nav>
                <a href="/">Home</a>
                <a href="/add">Add New Post</a>
            </nav>
            
            <div class="container">
                <main>
                    {posts_html}
                </main>
            </div>
            
            <footer>
                <p>&copy; 2025 My Project Blog. Built with Python & HTML.</p>
            </footer>
        </body>
        </html>
        """
    
    def get_add_post_html(self):
        return """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Add New Post - My Project Blog</title>
            <style>
                * {
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }
                
                body {
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    background-color: #f4f4f4;
                }
                
                .container {
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }
                
                header {
                    background: #2c3e50;
                    color: white;
                    padding: 1rem 0;
                    margin-bottom: 2rem;
                    text-align: center;
                }
                
                h1 {
                    font-size: 2.5rem;
                    margin-bottom: 0.5rem;
                }
                
                nav {
                    background: #34495e;
                    padding: 1rem 0;
                    text-align: center;
                    margin-bottom: 2rem;
                }
                
                nav a {
                    color: white;
                    text-decoration: none;
                    padding: 0.5rem 1rem;
                    margin: 0 0.5rem;
                    border-radius: 4px;
                    transition: background 0.3s;
                }
                
                nav a:hover {
                    background: #2c3e50;
                }
                
                .form-container {
                    background: white;
                    padding: 2rem;
                    border-radius: 8px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                }
                
                .form-group {
                    margin-bottom: 1.5rem;
                }
                
                label {
                    display: block;
                    margin-bottom: 0.5rem;
                    font-weight: bold;
                    color: #2c3e50;
                }
                
                input[type="text"],
                input[type="email"],
                textarea {
                    width: 100%;
                    padding: 0.8rem;
                    border: 1px solid #ddd;
                    border-radius: 4px;
                    font-size: 1rem;
                    font-family: inherit;
                }
                
                textarea {
                    height: 200px;
                    resize: vertical;
                }
                
                button {
                    background: #3498db;
                    color: white;
                    padding: 0.8rem 2rem;
                    border: none;
                    border-radius: 4px;
                    font-size: 1rem;
                    cursor: pointer;
                    transition: background 0.3s;
                }
                
                button:hover {
                    background: #2980b9;
                }
                
                .cancel-btn {
                    background: #95a5a6;
                    margin-left: 1rem;
                }
                
                .cancel-btn:hover {
                    background: #7f8c8d;
                }
            </style>
        </head>
        <body>
            <header>
                <div class="container">
                    <h1>Add New Post</h1>
                </div>
            </header>
            
            <nav>
                <a href="/">Home</a>
                <a href="/add">Add New Post</a>
            </nav>
            
            <div class="container">
                <div class="form-container">
                    <form method="POST" action="/add">
                        <div class="form-group">
                            <label for="title">Post Title:</label>
                            <input type="text" id="title" name="title" required>
                        </div>
                        
                        <div class="form-group">
                            <label for="author">Author:</label>
                            <input type="text" id="author" name="author" value="Developer">
                        </div>
                        
                        <div class="form-group">
                            <label for="content">Content:</label>
                            <textarea id="content" name="content" required placeholder="Write your blog post content here..."></textarea>
                        </div>
                        
                        <button type="submit">Publish Post</button>
                        <a href="/" class="cancel-btn" style="display: inline-block; padding: 0.8rem 2rem; text-decoration: none; color: white; background: #95a5a6; border-radius: 4px; margin-left: 1rem;">Cancel</a>
                    </form>
                </div>
            </div>
        </body>
        </html>
        """
    
    def get_single_post_html(self, post):
        return f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{post['title']} - My Project Blog</title>
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    background-color: #f4f4f4;
                }}
                
                .container {{
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                
                header {{
                    background: #2c3e50;
                    color: white;
                    padding: 1rem 0;
                    margin-bottom: 2rem;
                    text-align: center;
                }}
                
                h1 {{
                    font-size: 2.5rem;
                    margin-bottom: 0.5rem;
                }}
                
                nav {{
                    background: #34495e;
                    padding: 1rem 0;
                    text-align: center;
                    margin-bottom: 2rem;
                }}
                
                nav a {{
                    color: white;
                    text-decoration: none;
                    padding: 0.5rem 1rem;
                    margin: 0 0.5rem;
                    border-radius: 4px;
                    transition: background 0.3s;
                }}
                
                nav a:hover {{
                    background: #2c3e50;
                }}
                
                .post {{
                    background: white;
                    padding: 2rem;
                    border-radius: 8px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                }}
                
                .post h2 {{
                    color: #2c3e50;
                    margin-bottom: 0.5rem;
                    font-size: 2rem;
                }}
                
                .meta {{
                    color: #666;
                    font-size: 0.9rem;
                    margin-bottom: 1.5rem;
                    padding-bottom: 1rem;
                    border-bottom: 1px solid #eee;
                }}
                
                .content {{
                    font-size: 1.1rem;
                    line-height: 1.8;
                    white-space: pre-wrap;
                }}
                
                .back-link {{
                    display: inline-block;
                    margin-top: 2rem;
                    color: #3498db;
                    text-decoration: none;
                    font-weight: bold;
                }}
                
                .back-link:hover {{
                    text-decoration: underline;
                }}
            </style>
        </head>
        <body>
            <header>
                <div class="container">
                    <h1>My Project Blog</h1>
                </div>
            </header>
            
            <nav>
                <a href="/">Home</a>
                <a href="/add">Add New Post</a>
            </nav>
            
            <div class="container">
                <article class="post">
                    <h2>{post['title']}</h2>
                    <div class="meta">By {post['author']} on {post['date']}</div>
                    <div class="content">{post['content']}</div>
                    <a href="/" class="back-link">← Back to Blog</a>
                </article>
            </div>
        </body>
        </html>
        """

def run_server(port=8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, BlogHandler)
    print(f"Blog server running on http://localhost:{port}")
    print("Press Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        httpd.server_close()

if __name__ == "__main__":
    run_server()
