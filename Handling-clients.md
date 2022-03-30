# Access log

[Tempesta FW](https://github.com/tempesta-tech/tempesta) prints access log to the kernel log.
The access log is switched off by default, but you can switch it on with the global
configuration option
```
access_log on;
```
You can fetch the access log records with:
```
# dmesg |grep 'tempesta fw'
[367562.584711] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET / HTTP/1.1" 200 25207 "-" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.731121] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/forkme.png HTTP/1.1" 200 6040 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.786937] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/features.png HTTP/1.1" 200 3547 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.787396] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/accel.png HTTP/1.1" 200 2505 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.790298] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /css/main.min.css HTTP/1.1" 200 8531 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.798147] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/security.png HTTP/1.1" 200 2023 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.798543] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/header_s1.png HTTP/1.1" 200 31288 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.817580] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /js/prism.min.js HTTP/1.1" 200 21634 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.823057] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/lb.png HTTP/1.1" 200 1776 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.828901] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /js/main.min.js HTTP/1.1" 200 4354 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367562.832737] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /css/prism.min.css HTTP/1.1" 200 2437 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367563.056342] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/github.svg HTTP/1.1" 200 2865 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367563.058078] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/support.png HTTP/1.1" 200 4462 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
[367563.061045] [tempesta fw] 192.168.100.1 "tempesta-tech.com" "GET /img/db.png HTTP/1.1" 200 3962 "https://tempesta-tech.com/" "Mozilla/5.0 (X11; Linux x86_64; rv:91.0) Gecko/20100101 Firefox/91.0"
```
The log format is:
- local time
- "tempesta fw" banner to fetch the records
- remote client IP
- vhost name
- request line
- response status
- response bytes sent
- Referer request header value
- User-Agent request header value

Some of the headers values can be arbitrarily long if you don't use
[special limits](HTTP-security#message-level-limits),
so [Tempesta FW](https://github.com/tempesta-tech/tempesta) may truncate the strings for the access log. If the string is
truncated, then it has `...` suffix.


# Listening address

Tempesta listens to incoming connections on specified address and port.
The syntax is as follows:
```
listen <PORT> | <IPADDR>[:PORT] [proto=http|https|h2];
```
`IPADDR` may be either IPv4 or IPv6 address. Host names are not allowed.
IPv6 address must be enclosed in square brackets (e.g. "[::0]" but not "::0").
If only `PORT` is specified, then address 0.0.0.0 (but not [::1]) is used.
If only `IPADDR` is specified, then default HTTP port 80 is used.

Tempesta opens one socket for each `listen` directive. Multiple `listen`
directives may be defined to listen on multiple addresses/ports.
If `listen` directive is not defined in the configuration file,
then by default Tempesta listens on IPv4 address 0.0.0.0 and port 80,
which is an equivalent to `listen 80` directive.

Below are examples of `listen` directive:
```
listen 80;
listen 443 proto=h2;
listen [::0]:80;
listen 127.0.0.1:8001;
listen [::1]:8001;
```

It is allowed to specify the type of listening socket via the `proto` attribute.
At the moment following values for `proto` attribute are supported: `http` (means
HTTP/1.1 over TCP), `https` (means HTTP/1.1 over TLS) and `h2` (means HTTP/2
over TLS). If `proto` option is absent, then `proto=http` is supposed by default.  

**NOTE: currently, the implementation of HTTP/2 is partial and not yet completed.**

**HTTP/2 provides better performance, so since 0.9 (Beta) HTTP/1 on client
side will be deprecated and all new features will got to HTTP/2 only.
HTTP/1 on server side will still be suported and developed.**

# Keep-alive timeout

Tempesta may use a single TCP connection to send and receive multiple HTTP
requests/responses. The syntax is as follows:
```
keepalive_timeout <TIMEOUT>;
```
`TIMEOUT` is a timeout in seconds during which a keep-alive client connection
will stay open in Tempesta. The zero value disables keep-alive client
connections. Default value is 75.

Below are examples of `keepalive_timeout` directive:
```
keepalive_timeout 75;
```

Tempesta FW supports proxying HTTP/1 websocket clients. For it there is separate option:
```
client_ws_timeout <TIMEOUT>;
```
`TIMEOUT` is a timeout in seconds between consequtive messages on websocket level. If none messages arrives in it
then Tempesat FW closes websocket connection. Default value is 3600 seconds. This option ovverides `keepalive_timeout`.

# Error responses

[Tempesta FW](https://github.com/tempesta-tech/tempesta) allows to configure the error response behavior: send HTTP error
message to a client or just silently block the message (requests and responses).
This can be configured for malformed and malicious message differently - via
directive `block_action`:
```
block_action <MSG_TYPE> <ACTION> [OPTIONS];
```
`MSG_TYPE`: type of incoming message (e.g. malicious).

`ACTION`: operation which Tempesta must perform with specified message type.

`OPTIONS`: currently only **nolog** option is supported.

The following `MSG_TYPE` keywords are supported:
* **error** Means that action must be applied only to malformed messages.
* **attack** Action must be applied only to malicious (attack) messages.

The following `ACTION` keywords are supported:
* **drop** Tempesta must block message silently (response won't be generated).
* **reply** Response with appropriate error status will be sent to client.

The **nolog** option stated that information about error/attack situation must
not be logged (by default logging is enabled).

Default setting are as follows:
```
block_action error reply;
block_action attack drop;
```

**NOTE** While it makes senese to drop an attack as early as possible and with
as little spent resources as possible, especially for DDoS, many browsers are
retrying failed or timed out requests. In practice, `drop` action, even for
attack message types, may make a regular browser to retry an erroneously blocked
request, while leads to rate limiting on [Tempesta FW](https://github.com/tempesta-tech/tempesta) side with following banning
of the client. Thus, we recommend to use `reply` action in regular installations.


# Custom error pages

Administrator can specify files with page bodies for error responses generated
by [Tempesta FW](https://github.com/tempesta-tech/tempesta). The syntax in Tempesta configuration file is as follows:
```
response_body <status_code> <file>;
```

* **status_code** HTTP status code for which page body must be applied.
Currently only three-digit status codes are supported (e.g. `404`, `500` etc.).
Also the special form `DIG*` (e.g `4*`) is supported to cover the group of
codes in one directive.
* **file** Path to file with page body.

Below are examples:
```
response_body 403 /path/to/403.html;
response_body 5* /path/to/5xx.html;
```
These directive can be specified repeatedly. In case of the same status codes
(or code groups) are repeated, the latter directive overwrites the former one.
There is one exception in this rule: directive with simple status code has
always higher priority than directive with group of codes (`4*`, `5*`); thus,
directive with simple status code cannot be overwritten by directive with group
of codes.

By default error responses are sent without bodies.


# Whitelist marks

White list marks are intended to designate HTTP requests from particular sources
as allowable to bypass
[Frang](HTTP-security#Frang-security-limits-enforcing-module) and
Sticky cookies modules. The syntax is as follows:
```
whilelist_mark <marks>
```
* `<marks>` is a list of space separated marks (integers in range from 0 to
4294967295), which can be set for particular types of network packets via
nftables, iptables or bpfilter interfaces to designate such packets as allowable to bypass
[Frang](HTTP-security#Frang-security-limits-enforcing-module)
filtering and Sticky cookies procedures of [Tempesta FW](https://github.com/tempesta-tech/tempesta).

By default white list marks are disabled.  
Example:
```
whilelist_mark 1 7531 777 11235;
```

# Client resource accounting

The current accounting data for [HTTP limits](HTTP-security#Frang-security-limits-enforcing-module) is stored with the client descruptor. This data is kept for some time after closing all connections for a given client in order to take better account of security restrictions. When the connection is established, the client is determined by the address of the peer from which it is received. When processing requests, the client can be precised using the User-Agent and X-Forwarded-For headers.

# Cache DB
During Tempesta work client accounting data is stored in a database that is configured by the following options:

`сlient_db <PATH_TO_DB>`: Path to a client database file used as a storage for clients info.

Defaults: `/opt/tempesta/db/client.tdb`
The PATH must be absolute and the directory must exist. The database file must end with `.tbd`. 

***

`client_tbl_size <SIZE>`: Size of the Tempesta DB file in bytes used as client accounting data storage.

Defaults: `16777216` (16MB).
Suffixes like 'MB' are not supported yet. The size must be multiple of 2MB (Tempesta DB extent size).

# Filter DB

Clients can be permanently blocked according to
[security limits](HTTP-security).
The blocked client IP addresses are stored in the filter Tempesta DB table.

There are two configuration options for the table:

`filter_db <PATH_TO_DB>`: Path to the database file.

Defaults: `/opt/tempesta/db/filter.tdb`
The PATH must be absolute and the directory must exist. The database file must end with `.tbd`. 

***

`filter_tbl_size <SIZE>`: Size of the Tempesta DB file in bytes.

Defaults: `16777216` (16MB).
Suffixes like 'MB' are not supported yet. The size must be multiple of 2MB (Tempesta DB extent size).

