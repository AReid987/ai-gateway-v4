# Infrastructure Package

This package serves as a centralized location for deployment configurations and infrastructure-as-code assets.

## Structure

```bash
packages/infrastructure/
├── nginx/
│   └── nginx.conf       # Reverse proxy configuration
├── docker/              # Docker related templates
└── scripts/             # Deployment utility scripts
```

## Nginx Configuration

The `nginx.conf` is designed to sit in front of the AI Gateway and other services.

- **Port 80**: Main entry point.
- **Upstreams**:
    - `omni-gateway`: Routes API traffic.
    - `omni-dashboards`: Routes Grafana/Web traffic.

## Usage

These files are primarily consumed by the `docker-compose.yml` in `apps/gateway`.
