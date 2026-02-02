# Use official lightweight Python image
FROM python:3.11-slim

# Install Tkinter and X11 dependencies (Required for GUI)
RUN apt-get update && apt-get install -y \
    python3-tk \
    libx11-6 \
    xauth \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Default command: Run the CLI help to show it works
CMD ["python", "main.py", "--help"]