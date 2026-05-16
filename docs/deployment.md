# AIApexIQ Deployment Guide

## Overview

This guide covers deploying AIApexIQ in production environments, including configuration, security, monitoring, and scaling considerations.

## Prerequisites

- Python 3.10 or higher
- pip package manager
- Virtual environment tool (venv or virtualenv)
- Web server or reverse proxy (nginx, Apache, or Caddy)
- SSL certificate (for HTTPS)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/AIApexIQ.git
cd AIApexIQ
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your production settings
```

## Configuration

### Environment Variables

Edit `.env` file with production values:

```bash
# Production API Configuration
API_HOST=127.0.0.1  # Bind to localhost when using reverse proxy
API_PORT=8000
API_WORKERS=4  # Adjust based on CPU cores (2-4 per core)
API_RELOAD=false  # Disable auto-reload in production

# CORS - Specify allowed origins
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Logging
LOG_LEVEL=warning  # Use 'info' for more verbose logs

# File Upload Limits
MAX_UPLOAD_SIZE_MB=50
```

### Worker Configuration

Calculate optimal workers:
```
workers = (2 × CPU_cores) + 1
```

For a 4-core server: `API_WORKERS=9`

## Running the Application

### Development Mode

```bash
uvicorn backend.api:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn backend.api:app \
  --host 127.0.0.1 \
  --port 8000 \
  --workers 4 \
  --log-level warning \
  --no-access-log
```

### Using Gunicorn (Alternative)

Install Gunicorn:
```bash
pip install gunicorn
```

Run with Gunicorn:
```bash
gunicorn backend.api:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 127.0.0.1:8000 \
  --log-level warning \
  --access-logfile - \
  --error-logfile -
```

## Reverse Proxy Configuration

### Nginx

Create `/etc/nginx/sites-available/aiapexiq`:

```nginx
upstream aiapexiq {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL Configuration
    ssl_certificate /path/to/fullchain.pem;
    ssl_certificate_key /path/to/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # File Upload Size Limit
    client_max_body_size 50M;

    # Proxy Settings
    location / {
        proxy_pass http://aiapexiq;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts for large file uploads
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }

    # Static Files (optional caching)
    location /static/ {
        alias /path/to/AIApexIQ/frontend/;
        expires 1d;
        add_header Cache-Control "public, immutable";
    }

    # Gzip Compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/json application/javascript application/xml+rss;
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/aiapexiq /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Apache

Create `/etc/apache2/sites-available/aiapexiq.conf`:

```apache
<VirtualHost *:80>
    ServerName yourdomain.com
    ServerAlias www.yourdomain.com
    
    Redirect permanent / https://yourdomain.com/
</VirtualHost>

<VirtualHost *:443>
    ServerName yourdomain.com
    ServerAlias www.yourdomain.com

    SSLEngine on
    SSLCertificateFile /path/to/fullchain.pem
    SSLCertificateKeyFile /path/to/privkey.pem

    # Security Headers
    Header always set X-Frame-Options "SAMEORIGIN"
    Header always set X-Content-Type-Options "nosniff"
    Header always set X-XSS-Protection "1; mode=block"
    Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains"

    # Proxy Configuration
    ProxyPreserveHost On
    ProxyPass / http://127.0.0.1:8000/
    ProxyPassReverse / http://127.0.0.1:8000/

    # File Upload Size
    LimitRequestBody 52428800

    ErrorLog ${APACHE_LOG_DIR}/aiapexiq_error.log
    CustomLog ${APACHE_LOG_DIR}/aiapexiq_access.log combined
</VirtualHost>
```

Enable required modules and site:
```bash
sudo a2enmod ssl proxy proxy_http headers
sudo a2ensite aiapexiq
sudo apache2ctl configtest
sudo systemctl reload apache2
```

## Systemd Service

Create `/etc/systemd/system/aiapexiq.service`:

```ini
[Unit]
Description=AIApexIQ Race Intelligence API
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/AIApexIQ
Environment="PATH=/path/to/AIApexIQ/venv/bin"
ExecStart=/path/to/AIApexIQ/venv/bin/uvicorn backend.api:app \
    --host 127.0.0.1 \
    --port 8000 \
    --workers 4 \
    --log-level warning

# Restart policy
Restart=always
RestartSec=10

# Security
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/path/to/AIApexIQ/sessions

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable aiapexiq
sudo systemctl start aiapexiq
sudo systemctl status aiapexiq
```

## Docker Deployment

### Dockerfile

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY sample_data/ ./sample_data/
COPY docs/ ./docs/

# Create non-root user
RUN useradd -m -u 1000 aiapexiq && \
    chown -R aiapexiq:aiapexiq /app
USER aiapexiq

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "backend.api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  aiapexiq:
    build: .
    ports:
      - "8000:8000"
    environment:
      - API_HOST=0.0.0.0
      - API_PORT=8000
      - API_WORKERS=4
      - LOG_LEVEL=warning
    volumes:
      - ./sessions:/app/sessions
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

Build and run:
```bash
docker-compose up -d
docker-compose logs -f
```

## Security Considerations

### 1. HTTPS/TLS
- Always use HTTPS in production
- Obtain SSL certificates from Let's Encrypt or a trusted CA
- Configure strong TLS protocols and ciphers

### 2. CORS Configuration
- Restrict `CORS_ORIGINS` to specific domains
- Never use `*` in production

### 3. File Upload Security
- Validate file types and sizes
- Scan uploaded files for malware (if applicable)
- Store uploads in a secure location

### 4. Rate Limiting
Implement rate limiting at the reverse proxy level:

```nginx
# Nginx rate limiting
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;

location /analyze {
    limit_req zone=api burst=20 nodelay;
    proxy_pass http://aiapexiq;
}
```

### 5. Firewall Configuration
```bash
# Allow only necessary ports
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable
```

### 6. Regular Updates
```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Update Python dependencies
pip install --upgrade -r requirements.txt
```

## Monitoring

### Health Check Endpoint

Monitor `/health` endpoint:
```bash
curl http://localhost:8000/health
```

### Log Monitoring

View application logs:
```bash
# Systemd service logs
sudo journalctl -u aiapexiq -f

# Docker logs
docker-compose logs -f aiapexiq
```

### Uptime Monitoring

Use services like:
- UptimeRobot
- Pingdom
- StatusCake
- Custom monitoring with Prometheus + Grafana

### Performance Monitoring

Monitor key metrics:
- Response times
- Request rates
- Error rates
- CPU and memory usage
- Disk I/O

## Backup and Recovery

### Backup Strategy

1. **Application Code:** Version controlled in Git
2. **Configuration:** Backup `.env` file securely
3. **Session Data:** Backup `sessions/` directory (if implemented)
4. **Database:** Regular database backups (if implemented)

### Backup Script

```bash
#!/bin/bash
BACKUP_DIR="/backups/aiapexiq"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup configuration
cp .env "$BACKUP_DIR/env_$DATE"

# Backup sessions (if applicable)
tar -czf "$BACKUP_DIR/sessions_$DATE.tar.gz" sessions/

# Keep only last 7 days of backups
find "$BACKUP_DIR" -type f -mtime +7 -delete
```

## Scaling

### Horizontal Scaling

1. **Load Balancer:** Use nginx or HAProxy
2. **Multiple Instances:** Run multiple API instances
3. **Shared Storage:** Use network storage for sessions

### Vertical Scaling

1. **Increase Workers:** Adjust `API_WORKERS` based on CPU cores
2. **Optimize Resources:** Monitor and adjust memory/CPU allocation
3. **Database Optimization:** Add indexes, optimize queries (future)

## Troubleshooting

### Common Issues

**Issue:** API not responding
```bash
# Check service status
sudo systemctl status aiapexiq

# Check logs
sudo journalctl -u aiapexiq -n 50
```

**Issue:** High memory usage
```bash
# Reduce workers
# Edit .env: API_WORKERS=2
sudo systemctl restart aiapexiq
```

**Issue:** Slow file uploads
```bash
# Increase nginx timeouts
# Edit nginx config: proxy_read_timeout 600s;
sudo systemctl reload nginx
```

## Maintenance

### Regular Tasks

- **Daily:** Monitor logs and error rates
- **Weekly:** Review performance metrics
- **Monthly:** Update dependencies and security patches
- **Quarterly:** Review and optimize configuration

### Update Procedure

```bash
# 1. Backup current version
git tag -a v$(date +%Y%m%d) -m "Backup before update"

# 2. Pull latest changes
git pull origin main

# 3. Update dependencies
source venv/bin/activate
pip install --upgrade -r requirements.txt

# 4. Run tests
pytest tests/

# 5. Restart service
sudo systemctl restart aiapexiq

# 6. Verify health
curl http://localhost:8000/health
```

## Support

For deployment issues or questions:
- Check logs: `sudo journalctl -u aiapexiq -f`
- Review documentation: `docs/`
- Test locally first before deploying to production

## Checklist

Before going live:

- [ ] SSL certificate installed and configured
- [ ] CORS origins restricted to production domains
- [ ] Environment variables configured for production
- [ ] Reverse proxy configured and tested
- [ ] Systemd service enabled and running
- [ ] Firewall rules configured
- [ ] Monitoring and alerting set up
- [ ] Backup strategy implemented
- [ ] Load testing completed
- [ ] Security audit performed
- [ ] Documentation reviewed and updated