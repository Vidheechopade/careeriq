# ============================================================
# STAGE 1 — Frontend Builder (Node.js)
# Builds the React + Vite app into a static dist folder
# ============================================================
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend

# Install npm dependencies
COPY frontend/package*.json ./
RUN npm install

# Copy all frontend source files
COPY frontend/ ./

# Build production assets into /app/frontend/dist
RUN npm run build


# ============================================================
# STAGE 2 — Production Runner (Python + Flask + Gunicorn)
# Serves the Flask API and the React static build together
# ============================================================
FROM python:3.11-slim AS production

WORKDIR /app/backend

# Install system dependencies required by spaCy & PyMuPDF
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libmupdf-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Download the spaCy English model
RUN python -m spacy download en_core_web_sm

# Copy the Flask backend source code
COPY backend/ ./

# Copy the built React frontend from Stage 1
COPY --from=frontend-builder /app/frontend/dist ../frontend/dist

# Create the uploads directory for resume file uploads
RUN mkdir -p uploads

# Set the database to persist inside the container's data directory
ENV SQLALCHEMY_DATABASE_URI=sqlite:////app/backend/careeriq.db

# Expose port 5001 for the application
EXPOSE 5001

# Start the app with Gunicorn (production WSGI server)
# 2 worker processes, binding to all interfaces on port 5001
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-5001} --workers 2 --timeout 120 'app:create_app()'"]
