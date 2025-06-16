
### # High-performance access log processor for Tempesta FW that streams HTTP access logs to ClickHouse via memory-mapped buffers.

## Overview

`tfw_logger` is a specialized daemon that:
- Reads HTTP access log data from Tempesta FW kernel module via mmap device
- Processes log events in real-time using multi-threaded workers  
- Streams data to ClickHouse for analytics and monitoring
- Provides CPU affinity optimization for high-throughput scenarios

## Architecture

```
HTTP Request → Tempesta FW → mmap buffer → tfw_logger → ClickHouse
                    ↓
                /dev/tempesta_mmap_log
                    ↓
            [Worker Thread 1] [Worker Thread 2] ... [Worker Thread N]
                    ↓
                ClickHouse Database
```

## Configuration

### Tempesta FW Configuration

Add to your `tempesta_fw.conf`:

```
# Enable access logging with tfw_logger
access_log dmesg tfw_logger=/path/to/tfw_logger.json;
```

### TFW Logger Configuration

Create JSON configuration file (e.g., `/etc/tempesta/tfw_logger.json`):

```json
{
    "log_path": "/var/log/tempesta/tfw_logger.log",
    "buffer_size": 16777216,
    "clickhouse": {
        "host": "localhost",
        "port": 9000,
        "user": "tempesta_user",
        "password": "secure_password",
        "max_events": 1000,
        "max_wait_ms": 100
    }
}
```

### Configuration Options

| Option | Description | Default | Example |
|--------|-------------|---------|---------|
| `log_path` | Path to tfw_logger log file | `/var/log/tempesta/tfw_logger.log` | |
| `buffer_size` | mmap buffer size in bytes (≥4096) | `4194304` (4MB) | `16777216` |
| `clickhouse.host` | ClickHouse server hostname | `localhost` | `clickhouse.example.com` |
| `clickhouse.port` | ClickHouse native protocol port | `9000` | `9000` |  
| `clickhouse.table_name` | ClickHouse table name | `access_log` | `custom_access_log` |
| `clickhouse.user` | ClickHouse username (optional) | - | `tempesta_user` |
| `clickhouse.password` | ClickHouse password (optional) | - | `secure_password` |
| `clickhouse.max_events` | Batch size for inserts | `1000` | `500` |
| `clickhouse.max_wait_ms` | Max wait time before force commit | `100` | `200` |

### Buffer Size Guidelines

- **Small deployments**: 4MB (`4194304`)
- **Medium traffic**: 16MB (`16777216`) 
- **High traffic**: 64MB+ (`67108864`)
- **Enterprise**: 256MB+ (`268435456`)

Buffer size must be multiple of page size and ≥4096 bytes.

## Access Log Schema

TFW Logger creates the following ClickHouse table structure:

```sql
CREATE TABLE access_log.access_log (
    timestamp DateTime64(3),
    addr IPv6,
    method UInt8,
    status UInt16, 
    content_length UInt64,
    response_time UInt64,
    host String,
    uri String,
    user_agent String,
    referer String,
    dropped_events UInt64
) ENGINE = MergeTree()
ORDER BY timestamp;
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | DateTime64(3) | Request timestamp with millisecond precision |
| `addr` | IPv6 | Client IP address (IPv4 mapped to IPv6) |
| `method` | UInt8 | HTTP method (GET=1, POST=2, etc.) |
| `status` | UInt16 | HTTP response status code |
| `content_length` | UInt64 | Response content length in bytes |
| `response_time` | UInt64 | Response time in microseconds |
| `host` | String | Host header value |
| `uri` | String | Request URI path and query |
| `user_agent` | String | User-Agent header |
| `referer` | String | Referer header |
| `dropped_events` | UInt64 | Number of dropped events (monitoring) |

## Installation and Usage

### 1. Build TFW Logger

```bash
cd tempesta/logger
make build
```

### 2. Create Configuration

```bash
# Generate default configuration
./tfw_logger --generate --config /etc/tempesta/tfw_logger.json

# Edit configuration as needed
sudo nano /etc/tempesta/tfw_logger.json
```

### 3. Setup ClickHouse

```sql
-- Create database and user
CREATE DATABASE access_log;
CREATE USER tempesta_user IDENTIFIED BY 'secure_password';
GRANT ALL ON access_log.* TO tempesta_user;
```

### 4. Configure Tempesta FW

Add to `tempesta_fw.conf`:
```nginx
access_log dmesg tfw_logger=/etc/tempesta/tfw_logger.json;
```

### 5. Start Services

```bash
# Start Tempesta FW (creates mmap device)
sudo ./scripts/tempesta.sh --start

# TFW Logger will be started automatically by tempesta.sh
# Or start manually:
sudo ./logger/tfw_logger --config /etc/tempesta/tfw_logger.json
```

## Command Line Interface

```bash
# Show help
./tfw_logger --help

# Generate default configuration
./tfw_logger --generate --config /path/to/config.json

# Start with specific configuration
./tfw_logger --config /etc/tempesta/tfw_logger.json

# Override configuration options
./tfw_logger --config config.json --host clickhouse.example.com --port 9001 --table custom_access_log

# Test configuration
./tfw_logger --config config.json --help
```

### CLI Options

| Option | Description |
|--------|-------------|
| `--help, -h` | Show help message |
| `--generate, -g` | Generate default configuration file |
| `--config, -c PATH` | Path to JSON configuration file |
| `--host, -H HOST` | ClickHouse hostname (override) |
| `--port, -P PORT` | ClickHouse port (override) |  
| `--table, -t TABLE` | ClickHouse table name (override) |
| `--user, -u USER` | ClickHouse username (override) |
| `--password, -p PASS` | ClickHouse password (override) |
| `--log-path, -l PATH` | Log file path (override) |

## Performance Tuning

### CPU Affinity

TFW Logger automatically sets CPU affinity for worker threads:
- Each worker thread is bound to a specific CPU core
- Number of threads automatically matches available CPU cores (respects affinity/cgroups)
- Improves cache locality and reduces context switching

### Buffer Sizing

Larger buffers reduce syscall overhead but increase memory usage:

| Traffic Level | Buffer Size | Memory Usage |
|---------------|-------------|---------------|
| Low (< 1K RPS) | 4MB | ~4MB per worker |
| Medium (1K-10K RPS) | 16MB | ~16MB per worker |
| High (10K-100K RPS) | 64MB | ~64MB per worker |
| Enterprise (100K+ RPS) | 256MB+ | ~256MB+ per worker |

### ClickHouse Optimization

```sql
-- Optimize table for high-frequency inserts
ALTER TABLE access_log.access_log 
MODIFY SETTING merge_with_ttl_timeout = 3600;

-- Create materialized views for common queries
CREATE MATERIALIZED VIEW access_log.hourly_stats
ENGINE = SummingMergeTree()
ORDER BY (toStartOfHour(timestamp), status)
AS SELECT
    toStartOfHour(timestamp) as hour,
    status,
    count() as requests,
    avg(response_time) as avg_response_time
FROM access_log.access_log
GROUP BY hour, status;
```

## Monitoring

### Health Checks

```bash
# Check if tfw_logger is running
ps aux | grep tfw_logger

# Check log output
tail -f /var/log/tempesta/tfw_logger.log

# Verify ClickHouse connectivity
clickhouse-client --query "SELECT count() FROM access_log.access_log"
```

### Metrics

Monitor these key metrics:

```sql
-- Request rate
SELECT 
    toStartOfMinute(timestamp) as minute,
    count() as requests_per_minute
FROM access_log.access_log 
WHERE timestamp >= now() - INTERVAL 1 HOUR
GROUP BY minute 
ORDER BY minute;

-- Error rates  
SELECT 
    status,
    count() as count,
    count() * 100.0 / sum(count()) OVER () as percentage
FROM access_log.access_log
WHERE timestamp >= now() - INTERVAL 1 HOUR
GROUP BY status
ORDER BY count DESC;

-- Dropped events (buffer overruns)
SELECT max(dropped_events) as max_dropped 
FROM access_log.access_log
WHERE timestamp >= now() - INTERVAL 1 HOUR;
```

## Troubleshooting

### Common Issues

**TFW Logger won't start**
```bash
# Check if Tempesta FW is running
sudo ./scripts/tempesta.sh --status

# Verify mmap device exists
ls -la /dev/tempesta_mmap_log

# Check permissions
sudo chmod 666 /dev/tempesta_mmap_log  # Temporary fix
```

**Permission denied on mmap device**
```bash
# Run tfw_logger with appropriate permissions
sudo ./tfw_logger --config config.json

# Or fix device permissions permanently
sudo chown tempesta:tempesta /dev/tempesta_mmap_log
```

**ClickHouse connection failed**
```bash
# Test ClickHouse connectivity
clickhouse-client --host localhost --port 9000 --query "SELECT 1"

# Check user permissions
clickhouse-client --query "SHOW GRANTS FOR tempesta_user"
```

**High memory usage**
```bash
# Reduce buffer size in configuration
{
    "buffer_size": 4194304,  # Reduce from 16MB to 4MB
    "clickhouse": {
        "max_events": 500     # Reduce batch size
    }
}
```

### Log Analysis

Common log patterns:

```bash
# Successful startup
grep "Starting Tempesta FW Logger" /var/log/tempesta/tfw_logger.log

# Worker thread info
grep "worker threads started" /var/log/tempesta/tfw_logger.log  

# ClickHouse connectivity
grep "ClickHouse" /var/log/tempesta/tfw_logger.log

# Error patterns
grep -i error /var/log/tempesta/tfw_logger.log
```

## Integration Examples

### Basic Analytics Dashboard

```sql
-- Top pages by requests
SELECT 
    uri,
    count() as requests,
    avg(response_time) as avg_response_time_us
FROM access_log.access_log
WHERE timestamp >= now() - INTERVAL 1 DAY
GROUP BY uri
ORDER BY requests DESC
LIMIT 10;

-- Status code distribution
SELECT 
    status,
    count() as requests,
    count() * 100.0 / sum(count()) OVER () as percentage
FROM access_log.access_log  
WHERE timestamp >= now() - INTERVAL 1 DAY
GROUP BY status;

-- Traffic by hour
SELECT 
    toStartOfHour(timestamp) as hour,
    count() as requests,
    uniq(addr) as unique_visitors
FROM access_log.access_log
WHERE timestamp >= now() - INTERVAL 1 DAY  
GROUP BY hour
ORDER BY hour;
```

### Alerting Queries

```sql
-- High error rate alert
SELECT count() as error_count
FROM access_log.access_log
WHERE timestamp >= now() - INTERVAL 5 MINUTE
  AND status >= 500;

-- Slow response time alert  
SELECT count() as slow_requests
FROM access_log.access_log
WHERE timestamp >= now() - INTERVAL 5 MINUTE
  AND response_time > 1000000; -- > 1 second
```

## Development and Testing

TODO: Update this part after merge [[PR](https://github.com/tempesta-tech/tempesta/pull/2428)](https://github.com/tempesta-tech/tempesta/pull/2428)

### Quick Test

```bash
# Build and test
cd tempesta/logger
make build test

# Test with device access
sudo make test-integration
```