# Setup Logs

This directory contains logs from machine-setup execution runs.

## Log Files

- `setup-run-YYYYMMDD-HHMMSS.log` - Complete setup execution logs
- Includes timestamps, all output, errors, and warnings
- Preserved for post-hoc review and debugging

## Usage

Logs are automatically created when running:
```bash
./setup [profile] 2>&1 | tee logs/setup-run-$(date +%Y%m%d-%H%M%S).log
```

Or review existing logs:
```bash
# List all logs
ls -lh logs/

# View latest log
tail -f logs/setup-run-*.log

# Search logs
grep -i error logs/setup-run-*.log
```

## Retention

Logs are kept indefinitely for reference. Clean up old logs manually if needed:
```bash
# Remove logs older than 30 days
find logs/ -name "setup-run-*.log" -mtime +30 -delete
```
