# Description

tfw_logger is a utility designed to collect access logs from Tempesta FW and send them to a ClickHouse database. It facilitates efficient log processing and storage for advanced analytics and monitoring.

The following fields are currently included in the logs sent to ClickHouse:
* timestamp: The date and time of the request.
* address: The client's IPv6 address.
* method: The HTTP method used in the request.
* version: The HTTP protocol version.
* status: The HTTP response status code.
* response_content_length: The size of the response content in bytes.
* response_time: The time taken to process the request (in milliseconds).
* vhost: The name of the virtual host serving the request.
* uri: The requested URI.
* referer: The referrer URL.
* user_agent: The client's user agent string.
* dropped_events: Amount of dropped events.

Field method is a numerical value:
0: COPY  
1: DELETE  
2: GET  
3: HEAD  
4: LOCK  
5: MKCOL  
6: MOVE  
7: OPTIONS  
8: PATCH  
9: POST  
10: PROPFIND  
11: PROPPATCH  
12: PUT  
13: TRACE  
14: UNLOCK  
15: PURGE  
16: UNKNOWN  
17: INCOMPLETE 

Field version also is a numerical value:
0: INVALID
1: HTTP 0.9
2: HTTP 1.0
3: HTTP 1.1
4: HTTP 2

# Usage

Enable mmap log in the config file and specify Clickhouse server host and log path:

`access_log mmap mmap_host=localhost mmap_log=/var/log/tfw_logger.log`

Run Clickhouse server and start Tempesta FW. acces_log table will be automatically created and started to fill with logs data.