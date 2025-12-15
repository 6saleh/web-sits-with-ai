from app import create_app

# Create the Flask application instance
app = create_app()

if __name__ == '__main__':
    # This block is for local development without Gunicorn
    # In production, Gunicorn will use the 'app' variable directly
    app.run(debug=True, host='0.0.0.0', port=5000)
