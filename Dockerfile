FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY parse_torrents.py .

# Create output directory
RUN mkdir -p /output

# Make script executable
RUN chmod +x parse_torrents.py

# Run the script
CMD ["python", "parse_torrents.py"]
