Enable mmap log in the config file and specify Clickhouse server host and log path:
```access_log mmap mmap_host=localhost mmap_log=/var/log/tfw_logger.log```

Run Clickhouse server and create access_log table in Clickhouse client:
```CREATE TABLE IF NOT EXISTS access_log (timestamp DateTime64, address IPv6, method UInt8, version UInt8, status UInt16, response_content_length UInt32, response_time UInt32, vhost String, uri String, referer String, user_agent String, dropped_events UInt64, PRIMARY KEY(timestamp))```

Or use utils/make_access_log_table.sh script for table creation.