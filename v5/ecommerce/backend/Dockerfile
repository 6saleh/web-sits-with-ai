# Use official Python image as base
FROM python:3.9-slim-buster

# Set the working directory in the container
WORKDIR /app/backend

# Copy dependency files and install Python packages
# Use --disable-pip-version-check to speed up
COPY ./backend/requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt

# Copy the rest of the application files
COPY ./backend .

# Expose the port Flask app will run on
EXPOSE 5000

# Command to run the application using Gunicorn (production server)
# Use 'wsgi:app' to point Gunicorn to the 'app' object in wsgi.py
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "wsgi:app"]
