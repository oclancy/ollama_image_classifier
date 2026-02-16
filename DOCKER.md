# Docker Deployment Guide

## Quick Start with Docker

### Option 1: Docker Compose (Recommended)

This will start both Ollama and the Image Classifier API.

```bash
# Build and start services
docker-compose up -d

# Pull the vision model
docker exec ollama ollama pull llava

# Check logs
docker-compose logs -f classifier

# Test the API
curl http://localhost:8000/health
```

### Option 2: Docker Only

If you already have Ollama running locally:

```bash
# Build the image
docker build -t image-classifier .

# Run the container
docker run -d \
  -p 8000:8000 \
  -e OLLAMA_HOST=http://host.docker.internal:11434 \
  --name image-classifier \
  image-classifier

# Test
curl http://localhost:8000/health
```

## Configuration

### Environment Variables

- `OLLAMA_HOST`: Ollama server URL (default: http://localhost:11434)

### Volumes

Mount directories for:
- Sample images: `-v ./images:/app/examples/sample_images`
- Logs: `-v ./logs:/app/logs`
- Custom config: `-v ./config.yaml:/app/config.yaml`

## GPU Support

To enable GPU support for Ollama:

1. Install NVIDIA Container Toolkit
2. Uncomment the GPU section in `docker-compose.yml`
3. Restart services

```bash
docker-compose down
docker-compose up -d
```

## Scaling

Run multiple classifier instances:

```bash
docker-compose up -d --scale classifier=3
```

Use a load balancer (nginx, traefik) to distribute requests.

## Monitoring

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f classifier
docker-compose logs -f ollama
```

### Check Status
```bash
docker-compose ps
```

### Resource Usage
```bash
docker stats
```

## Troubleshooting

### Classifier can't connect to Ollama
- Check if Ollama is running: `docker-compose ps`
- Verify network: `docker network ls`
- Check environment variable: `OLLAMA_HOST`

### Model not found
```bash
# Pull model in Ollama container
docker exec ollama ollama pull llava
docker exec ollama ollama list
```

### Permission issues
```bash
# Fix volume permissions
sudo chown -R 1000:1000 logs/
```

## Production Deployment

### Security
1. Add authentication middleware
2. Use HTTPS (add nginx reverse proxy)
3. Restrict CORS origins
4. Add rate limiting

### Example with Nginx
```yaml
# Add to docker-compose.yml
nginx:
  image: nginx:alpine
  ports:
    - "80:80"
    - "443:443"
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf
    - ./ssl:/etc/nginx/ssl
  depends_on:
    - classifier
```

### Health Checks
```bash
# Built-in health check
docker inspect --format='{{.State.Health.Status}}' image-classifier
```

## Cleanup

```bash
# Stop services
docker-compose down

# Remove volumes (WARNING: deletes Ollama models)
docker-compose down -v

# Remove images
docker rmi image-classifier
docker rmi ollama/ollama
```

## Building for Different Platforms

```bash
# For ARM64 (e.g., Apple Silicon)
docker buildx build --platform linux/arm64 -t image-classifier:arm64 .

# For AMD64
docker buildx build --platform linux/amd64 -t image-classifier:amd64 .

# Multi-platform
docker buildx build --platform linux/amd64,linux/arm64 -t image-classifier:latest .
```
