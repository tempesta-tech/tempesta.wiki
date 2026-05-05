## Frang security limits enforcing module

**Frang** is an internal Tempesta module for enforcing security limits to
prevent Web attacks and mitigate HTTP(S) (D)DoS attacks. It uses static
limiting and checking of ingress HTTP requests.

Learn how to configure limits when
[migrating from NGINX.](Migration-Nginx#Limiting-access-to-proxied-http-resources)


Frang limits are split into two parts: *connection level* limits and *message level*
limits. The rules how the limits can be defined and the ways how malicious traffic
can be blocked differ for both of the types.

The main portion of it's logic is on the HTTP layer, so it's recommended that
`ip_block` option (disabled by default) is used to block malicious users
at IP layer.


The limits are described inside section `frang_limits`. The section may appear:

* at top level - to configure connection level limits and to override default
values for message level limits for vhosts below this directive section.
May appear multiple times. Implicit `default` vhost will use the last effective
set of the message level limits.

* inside `vhost` section - to override defaults for locations of the current
vhost below this directive section. May appear multiple times. Implicit `default`
location of the vhost will use the last effective set of the limits.

* inside `location` section - to configure message level limits for the current
location.

Even if section `frang_limits` is not stated in the configuration file, the
whole Frang subsystem is enabled with defaults.

The global Frang limits must be specified **before** all vhosts, which must
inherit the global limits.

See examples below how the limits can be configured and overridden.


### Connection level limits

Connection level limits are applied at very early processing stages,
when there is not enough data to determine target vhost. E.g. when a client
establishes connections or until full set of request headers is received.
Thus connection level limits are configured only _globally_.

Limits of this type can not work with
[`block_action`](https://github.com/tempesta-tech/tempesta/wiki/Handling-clients#error-responses),
which sends HTTP error messages, since a connection under inspection of
a limit from this section is either not yet established or is going to be
terminated, i.e. there is nowhere to send an error message.

If the limit is reached, then Tempesta FW resets a connection (sends TCP `RST`
segment) - this is true for all connection level limits.
A client can try to reestablish a connection and it can be serviced
if it satisfies all the limits this time and unless the `ip_block` is enabled.


***

`ip_block <SECONDS>`
The `<SECONDS>` parameter defines the block duration: if set to `0`, the block is permanent;
if set to a non-zero value, the block remains active for the specified number of seconds.
If `ip_block` is not specified in the configuration, it is disabled by default.

If disabled, client connections are closed when security events occur (the method
of closing depends on the `block_action attack` setting). If enabled, all existing
client connections from the specified IP address are immediately aborted
(via RST packets), and new connections from that IP are blocked for the specified
duration.
If `ip_block` is not specified in the configuration, it is disabled by default.

If `ip_block` is specified multiple times in the configuration, the last definition
always overrides the previous ones.

***

`request_rate NUM [TIME_FRAME_IN_SECONDS]`
Maximum number of requests per time frame from a single client across all its
connections. This directive can be used against DDoS 
[HTTP/2 Rapid Reset](https://github.com/tempesta-tech/tempesta/wiki/DDoS-mitigation#http2-rapid-reset). 
In the HTTP/2 mode the directive accounts the number of HEADERS frames (with and
without END_STREAM, END_HEADERS flags) sent by a client per second.
HTTP/2 opens a stream with sending HEADERS frame, so the option essentially limits
the number of new streams time frame.
The option can be used independently from `request_burst` limit, however set time
frame also affects `request_burst`.

`0` to disable the limit. Defaults: `NUM=0` (disabled), `TIME_FRAME_IN_SECONDS=1`.

> The rate limiter enforces a client to significantly reduce intensity once
a limit is reached. It accounts successful requests as well as filtered out and
"remembers" a client behavior for specified time frame. I.e. if the value of the
rate limit is 100 with time frame set to 1 and a client sends 150 requests per second,
Tempesta FW *will not* process 100 requests starting from the 2n second. Tempesta FW
accounts 150 requests for the 1st second, so roughly up to 50 extra requests are
accounted for the 2nd second and if client sends not more that 50 requests for
the 2nd second, it will get normal budget of 100 requests for the 3rd second.


***

`request_burst NUM`
Maximum burst of request rate on short periods of time (1/8 of `TIME_FRAME_IN_SECONDS`
specified for `request_rate`). This directive can be used against DDoS [HTTP/2 Rapid Reset](https://github.com/tempesta-tech/tempesta/wiki/DDoS-mitigation#http2-rapid-reset).
In HTTP/2 counts the number of HEADERS frames (with and without `END_STREAM, END_HEADERS` flags).
The option can be used independently from `request_rate` limit, however time frame set for `request_rate`
affects this directive. Example: set `request_rate 100 10` and `request_burst 30` it implies allowed only 30
requests per 1.25 second (1/8 of 10).

`0` to disable the limit. Defaults: `0` (disabled).

***

`tcp_connection_rate NUM [TIME_FRAME_IN_SECONDS]`
Maximum number of new connection openings (both TLS and non TLS) per time frame from a single client.
The option can be used independently from `tcp_connection_burst` limit, however set time
frame also affects `tcp_connection_burst`.

`0` to disable the limit. Defaults: `NUM=0` (disabled), `TIME_FRAME_IN_SECONDS=1`.

> The rate limiter enforces a client to significantly reduce intensity once
a limit is reached. It accounts successful connections as well as filtered out and
"remembers" a client behavior for for specified time frame. I.e. if the value of the rate limit
is 100 with time frame set to 1 and a client attempts to establish 150 connections per second, it
*will not* able to establish 100 connection starting from the 2n second. Tempesta FW
accounts 150 attempts for the 1st second, so roughly up to 50 extra connections are
accounted for the 2nd second and if client attempts to establish not more that 50
new connections for the 2nd second, it will get normal budget of 100 connections for the 3rd second.

***

`tcp_connection_burst NUM`
Maximum burst of new connection openings rate (both TLS and non TLS) on short periods 
of time (1/8 of `TIME_FRAME_IN_SECONDS` specified for `tcp_connection_rate`)
from a single client. Having that browsers may issue about 6 connections simultaneously
to a host, a reasonable value for the limit is `10-20`.
The option can be used independently from `tcp_connection_rate` limit, however time
frame set for `tcp_connection_rate` affects this directive. Example: set `tcp_connection_rate 70 10`
and `tcp_connection_burst 40` it implies allowed only 40 connection openings per 1.25 second (1/8 of 10).

`0` to disable the limit. Defaults: `0` (disabled).

***

`concurrent_tcp_connections [NUM]`
Maximum number of new concurrent connections (both TLS and non TLS) from a single client.
`0` to disable the limit. Defaults: `1000`.

***

`client_header_timeout [TIME]`
Maximum time in seconds to receive the whole HTTP headers set of incoming
request. When we receive the first block of the request header, we remember
the time when it was received. When the next block arrives, we check the time
of its arrival and if the waiting timeout exceeds the specified one, we drop
the request.
`0` to disable the limit. Defaults: `0` (disabled).

***

`client_body_timeout [TIME]`
Maximum time in seconds to receive the whole HTTP body of incoming
request. The behavior is same as for `client_header_timeout`.
`0` to disable the limit. Defaults: `0` (disabled).

***

`http_header_chunk_cnt [NUM]`
HTTP messages can be sent by parts. The option controls maximum number of parts
(chunks) in the request header part.
`0` to disable the limit. Defaults: `0` (disabled).

***

`http_body_chunk_cnt [NUM]`
HTTP messages can be sent by parts. The option controls maximum number of parts
(chunks) in the request body part.
`0` to disable the limit. Defaults: `0` (disabled).

***

`tls_connection_rate [NUM]`
Maximum number of new TLS sessions established with a single client per second.
Establishing a new TLS connection (handshake
processing) requires much more computations on server side than on resuming a
previous one. Malicious clients can DDoS server constantly establishing
thousands new TLS connection. With the option Tempesta blocks new connections
with a client, if it establishes new TLS connections too often.
`0` to disable the limit. Defaults: `0` (disabled).

> The rate limiter enforces a client to significantly reduce intensity once
a limit is reached. It accounts successful connections as well as filtered out and
"remembers" a client behavior for 1 second. I.e. if the value of the rate limit
is 100 and a client attempts to establish 150 connections per second, it
*will not* able to establish 100 connection starting from the 2n second. Tempesta Fw
accounts 150 attempts for the 1st second, so roughly up to 50 extra connections are
accounted for the 2nd second and if client attempts to establish not more that 50
new connections for the 2nd second, it will get normal budget of 100 connections for the 3rd second.

***

`tls_connection_burst [NUM]`
Maximum burst of new TLS sessions rate on short periods of time (125 ms) from a single client.
The option can be used independently from `tls_connection_rate` limit.
`0` to disable the limit. Defaults: `0` (disabled).

***

`tls_incomplete_connection_rate [NUM]`
Block client if it fails more than `NUM` TLS handshakes per second.
`0` to disable the limit. Defaults: `0` (disabled).

***

`http_hdr_len [NUM]`
Maximum length of the HTTP message whole header, including the header name and value.
Defaults: 0 (disabled).

This limit can trigger both the blocking on the IP layer (with ip_block option) or 
sending an HTTP error message (with block_action).

***

`http_header_cnt [NUM]`
Maximum number of HTTP headers and HTTP/2 pseudo headers in a HTTP message. `0` to disable the limit.
Defaults: `50`.

This limit can trigger both the blocking on the IP layer (with ip_block option) or 
sending an HTTP error message (with block_action).

### Accounting history

Some of the limits (all `*_burst` and `*_rate` limits) work using a
history ring buffer of 8 slots each of 125ms, so the tracking history is
1 second. This implies the property of amnesia: if a client has issued say
1000 requests immediately with only 10 requests per second in a rate limit,
then after 1 second it still can be normally serviced unless `ip_block`
was specified.

Minor bursts also can actually exceed the specified limit, but not more than
2 times. This may happen if the actual burst is tracked in 2 consequent
slots in the history buffer instead of one. Keep this in mind during configuration
and troubleshooting.


### Message level limits

Message level limits are accounted on later processing stages when
target vhost and location are already known. Such request can be configured
_globally_ as defaults, _per vhost_ and _per location_.

These limits can trigger both the blocking on the IP layer (with `ip_block` option)
or sending an HTTP error message (with
[`block_action`](https://github.com/tempesta-tech/tempesta/wiki/Handling-clients#error-responses)).
However, bear in mind how both of the options interact with each other, i.e. if both
of them are enabled like in the **wrong** configuration:
```
frang_limits {
    ip_block 0;
    http_ct_required true;
}
block_action attack reply;
```
If the `http_ct_required` rule is triggered, then Frang immediately calls the
IP filter, which
1. resets the client TCP connection with `RST` segment and
2. blocks the client IP on the Netfilter layer.
This means that we can not send any data, including an error HTTP response,
to the client. In other words, in this configuration `block_action` statement
for triggered `http_ct_required` rule is just *ignored*.


***

`http_uri_len [NUM]`
Maximum length of URI part in a request.`0` to disable the limit.
Defaults: `0` (disabled).

***

`http_body_len [NUM]`
Maximum length of HTTP message body of incoming request. `0` to disable the limit.
Defaults: `1073741824` (1 Gb).

***

`http_strict_host_checking [true|false]`
Apply additional "SHOULD" conditions to authority information from RFC 9112/9113:
- Enforce `Host` and `:authority` equality (HTTP/2)
- Enforce equality `host=...` part of `Forwarded` header and authority information (HTTP/1.1, HTTP/2)
- Enforce equality of absoluteURI host part and `Host` header (HTTP/1.1)

Defaults: `true`.

*Notice* While mismatching of SNI and virtual host names is the common source
of [vhost confusion](Vhost-Confusion)
Tempesta FW does not validate SNI against virtual host name at run time. Instead,
it validates Subject Alternative Names (SAN) on certificate loading for the vhost
and later, in run time, validates SNI against the available SANs.


***

`http_ct_required [true|false]`
Require presence of `Content-Type` header in a request. Ignored when `http_ct_vals` is present.
Defaults: `false`.

***

`http_trailer_split_allowed [true|false]`
Allow the same header appear in both request header part and chunked trailer
part. This capability helps to protect backend applications or API endpoints from attacks that attempt to exploit a specially crafted trailer or header. For example, this helps if the header contains appropriate data but the trailer contains malicious data.

Defaults: `false`.

***

`http_methods METHOD [METHOD]...`
The list of accepted HTTP methods (see
[OWASP recommendations](https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/02-Configuration_and_Deployment_Management_Testing/06-Test_HTTP_Methods)).

Full list of methods can be used here: copy, delete, get, head, lock, mkcol, move, options, patch, post, propfind, proppatch, purge, put, trace, unlock, unknown.

There is one special method (unknown) which makes any method outside this list acceptable.

Defaults: allowed get, post, head.

Example: `http_methods get post head;`

***

`http_ct_vals ["CONTENT_TYPE"]...`
The list of accepted values for `Content-Type` header. Note that the full types must
be specified, i.e. if you need to allow `text/html` and `text/plain`, then you
should specify `http_ct_vals "text/plain" "text/html"`, `http_ct_vals "text/*"`
**won't** match the required values.
Sets the value to `true` and ignore `false` for `http_ct_required`.
Defaults: limit disabled (all values are allowed).
Example: `http_ct_vals "text/plain" "text/html";`

***

`http_resp_code_block RESPONSE_CODE [RESPONSE_CODE]... LIMIT TIME_FRAME_IN_SECONDS`
Block client if it cause to many errors on backend server in the selected
time frame (responses from the Tempesta cache is not counted for this limit).
 See [Password crackers section](Web-security#password-crackers).
`RESPONSE_CODE` - status code in the response from backend server.
`LIMIT` - responses count.
`TIME_FRAME_IN_SECONDS` - size of sliding window to count the limit.
Defaults: limit disabled.
Example: `http_resp_code_block 403 404 502 20 5;`

***

`http_method_override_allowed [true|false]`
The option controls how the requests with method override headers
(`X-Http-Method`, `X-Method-Override`, `X-Http-Method-Override`) are processed.
Defaults: false.
If the option is disabled (defaults) such requests are blocked. If the option
is enabled, the overridden method is used as primary request method inside
request processing logic. The overridden method must be allowed by `http_methods`
directive, otherwise it will be blocked. Keep in mind that in all cases unsafe
method cannot override safe method (GET, HEAD, OPTIONS, TRACE, PROPFIND).


### Combinations with `block_action` and `ip_block`

To clarify possible combinations of `block_action` and `ip_block` let's
consider all the combinations:

* `ip_block` disabled, `block_action attack reply`: this configuration doesn't impact
   connection level limits, so if such a limit is triggered, then just TCP `RST`
   is sent to a malicious client. If a message level limit is triggered, then
   a TCP connection closed gracefully (`FIN`) and HTTP error response is sent.

* `ip_block` disabled, `block_action attack drop`: triggering a limit on any level
   leads to a TCP connection reset (`RST`) and no HTTP responses.

* `ip_block 0`, `block_action attack drop`: triggering a limit on any level
   leads to a TCP connection reset (`RST`), client IP blocking and no HTTP responses.

* `ip_block 0`, `block_action attack reply`: this is equivalent to the previous one
   for connection level limits (TCP `RST`, IP blocking and no HTTP responses), but
   for the message level limits this is a *misconfiguration* since `reply` doesn't
   work together with blocking IP (TCP can not operate with a blocked peer on the IP
   layer).


### Configuration examples

**Example 1.** Configure all Frang limits globally for all vhosts.
```bash
frang_limits {
    request_rate 20;
    request_burst 15;
    tcp_connection_rate 8;
    tcp_connection_burst 6;
    concurrent_tcp_connections 8;
    client_header_timeout 20;
    client_body_timeout 10;
    http_uri_len 1024;
    http_hdr_len 256;
    http_ct_required false;
    http_methods get post head;
    http_ct_vals "text/plain" "text/html";
    http_header_chunk_cnt 10;
    http_body_chunk_cnt 0;
    http_resp_code_block 403 404 502 20 5;
}

# The `frang_limits` section is listed before vhosts definitions, thus the
# vhosts and all their locations will be using the limits defined above.
vhost crm.example.com {
    ...
}
vhost example.com {
    ...
}
...
```

**Example 2.** Global/connection-level vs per-vhost/message limits.
```bash
listen 192.168.100.4:443 proto=https;

srv_group default {
	server 127.0.0.1:8080 conns_n=4;
}

vhost default {
	tls_certificate /root/tempesta/etc/tfw-root.crt;
	tls_certificate_key /root/tempesta/etc/tfw-root.key;

	resp_hdr_set Strict-Transport-Security "max-age=31536000; includeSubDomains";

	frang_limits {
		http_methods GET;
		http_uri_len 512;
		http_resp_code_block 400 403 404 3 10;
	}

	proxy_pass default;
}

cache 0;

frang_limits {
	client_header_timeout 20;
	client_body_timeout 10;
	http_header_chunk_cnt 10;
	http_body_chunk_cnt 0;
}

block_action attack reply;

http_chain {
	-> default;
}
```

**Example 3.** Overriding Frang limits default values.

```bash
# Any limits can be overridden, update just one to keep the example short.
frang_limits {
    http_uri_len 1024;
}

vhost crm.example.com {
    # No `frang_limits` section in this vhost, effective Frang configuration is:
    # http_uri_len 1024;
    ...
}

frang_limits {
    http_uri_len 2048;
}
# Frang configuration was updated, current defaults is:
# http_uri_len 2048;

vhost example.com {
    location prefix "/img/" {
        frang_limits {
            http_uri_len 3096;
        }
        # Frang configuration was updated inside location, current defaults is:
        # http_uri_len 3096;
    }
    location prefix "/video/" {
        # Frang configuration was not updated inside location, keep using
        # global defaults. Effective configuration is:
        # http_uri_len 2048;
    }

    frang_limits {
        http_uri_len 1024;
    }
    # Frang configuration was updated, current defaults for other locations is:
    # http_uri_len 1024;

    location prefix "/docs/" {
        # Frang configuration was not updated inside location, keep using
        # global defaults. Effective configuration is:
        # http_uri_len 1024;
    }

    # Frang limits for implicit default location is:
    # http_uri_len 1024;
}

vhost test-net.com {
    # Frang settings was updated multiple times in vhost `example.com` section,
    # but that changes doesn't affect global defaults. Effective configuration
    # is:
    # http_uri_len 2048;
}
...
```


## Custom character sets

Following configuration options define allowed character sets in various HTTP
fields:

* **http_uri_brange** - URI path. Note that Referer headers are also verified 
  by the characters set. 
  Disallowed characters - `0x00-0x20`

* **http_token_brange** - each header field value defined with 'token' by RFC
  7230, e.g. non-standard values for HTTP methods and HTTP headers: Connection, 
  Transfer-Encoding, Cookie name (note that value is processed with its own 
  alphabet `http_cookie_brange`).
  For example: `Connection: extension` - Tempesta FW checks all characters.
  Disallowed characters - `0x00-0x20, 0x2c, 0x3b`. 
  WARNING: please use this directive with caution. It checks a lot of headers 
  and may have an unexpected result.

* **http_qetoken_brange** - 'token' with DQUOTE and '=', e.g. non-standard values
  for headers - Cache-Control, Pragma, and Keep-Alive.
  For example: `Cache-Control: extension=100` - Tempesta FW checks all characters.
  Disallowed characters - `0x00-0x08 0x0a-0x1f 0x22 0x5c 0x7f`.

* **http_nctl_brange** - 'non-control characters' for generic filed values
  defined by RFC 7230 Apendix B and RFC 5234 Apendix B.1. Currently used for
  HTTP date headers, such as Expires, Date, Last-Modified in responses and
  If-Modified-Since in requests, extension values only.
  Disallowed characters - `0x00-0x1f`.

* **http_xff_brange** - X-Forwarded-For Node ID defined by RFC 7239.
  Disallowed characters - `0x00-0x20, 0x2c`

* **http_etag_brange** - ETag accepted characters set (RFC  7232 2.3). This 
  directive checks `if-none-match` header and value in quotes. It does 
  not check `W/` and `*`.
  Disallowed characters - `0x00-0x20, 0x22`

* **http_cookie_brange** - Cookie header values.
  Disallowed characters - `0x00-0x20, 0x3b, 0x3d`

* **http_ctext_vchar_brange** - 'ctext | VCHAR' headers, e.g. User-Agent.
  Disallowed characters - `0x00-0x1f`. 
  WARNING: please use this directive with caution. It checks a lot of headers
  and may have an unexpected result.

Receiving a forbidden character is considered an attack and this
connection will be closed.

```
Syntax:         <directive> <ranges>;
Default:        disabled
Context:        global
Reconfig:       false
Repeat:         false
```

`ranges` is a list of space separated ranges (integers in range [0-255])
or integers for single characters. Hex and decimal encodings are accepted.
Example:
```
http_uri_brange 0x2f 0x61-122 48 0x2A;
```


## HTTP Strict Transport Security (HSTS)

[HTTP Strict Transport Security (HSTS)](https://en.wikipedia.org/wiki/HTTP_Strict_Transport_Security)
is defined in ([RFC 6797](https://tools.ietf.org/html/rfc6797)) and can be
implemented just by adding `Strict-Transport-Security` header to a required
vhost or location:
```
resp_hdr_set Strict-Transport-Security "max-age=31536000; includeSubDomains"
```

# Relaxed Content-Type and Content-Length rules
Some implementations may send a `Content-Length: 0` header with status codes for which Content-Length is not allowed, violating RFC requirements.

> RFC 9110 8.6: A server MUST NOT send a Content-Length header field in any response with a status code of 1xx (Informational) or 204 (No Content).

However, when a response does not include a body but contains the `Content-Length: 0` header, Tempesta FW relaxes this rule and processes such messages as if they do not have the `Content-Length` header. The same behavior applies to requests with methods for which `Content-Length: 0` is not allowed.

Although sending a `Content-Type` header is not explicitly forbidden for messages with an empty body, Tempesta FW drops such requests by default. To allow processing of these messages, use the `http_allow_empty_body_content_type` configuration directive.

***

##### http_allow_empty_body_content_type

```
Syntax:         http_allow_empty_body_content_type true|false;
Default:        false
Context:        global
Reconfig:       false
Repeat:         false
```

The directive controls whether HTTP requests are allowed to include
a `Content-Type` header even when the message body is empty.


## HTTP/2 Control Frames Flood Protection

There are many of types of HTTP/2 floods and many of them employ control frames.
Tempesta FW protects against HTTP/2 control frame floods using special rate limiting,
which are by default (per a TCP client connection):

* 100 `PING` frames per second
* 5 `SETTINGS` frames per second
* 5 `RST_STREAM` frames per second
* 30 `PRIORITY` frames per second

For `WINDOW_UPDATE` frames Tempesta FW uses two different limits:

* Tempesta FW allows not more than 6 client `WINDOW UPDATE` frames per one `DATA` frame sent by Tempesta FW.
* Tempesta FW calculates minimal count of bytes to send in one http2 `DATA` frame (to prevent sending too small
  frames). This count is equal to minimum of (512 bytes, mtu - TLS_MAX_OVERHEAD (32 bytes), half of http2 window).
  Tempesta FW doesn't allow to send more then one `WINDOW_UPDATE` frame per this calculated limit. 

Tempesta FW provides two different settings to control these limits.
The both of them are used to multiply the number of allowed frames by the specified multiplier.

***

##### ctrl_frame_rate_multiplier

```
Syntax:         ctrl_frame_rate_multiplier 256;
Default:        1
Range:          1 - 65536
Context:        global
Reconfig:       true
Repeat:         false
```

##### window_update_frame_rate_multiplier

```
Syntax:         window_update_frame_rate_multiplier 256;
Default:        1
Range:          1 - 65536
Context:        global
Reconfig:       true
Repeat:         false
```

## Memory limits

Tempesta FW tracks per-client memory consumption to protect the system from memory exhaustion attacks (like slow read).

Memory usage is tracked across all connections associated with a client. Accounting is performed at both the network level (memory consumed by sk_buff structures) and the HTTP layer (memory used by various internal structures such as requests and responses).

Tempesta FW provides special setting to control client memory consumption.

***

##### client_mem

```
Syntax:         client_mem 100M 200M;
Default:        500M 1G
Range:          1K - 1G
Context:        global
Reconfig:       true
Repeat:         false
```

First value <soft limit> currently is not used, the second one <hard limit> is used to limit total client memory consumption. If client memory exceeded configured <hard limit> all client connections will be dropped with TCP RST (if `ip_block` is set, client will be also blocked by IP).

## Filtering

Let's see a simple example to understand Tempesta filtering.

Run Tempesta FW with Frang configured and put some load onto the system
to make Frang generate a blocking rule:
```
$ dmesg | grep frang
[tempesta] Warning: frang: connections max num. exceeded for 192.168.0.1: 9 (lim=8)
```
Frang's rate limiting
calls the filter module that stores the blocked IPs in Tempesta DB, so now we
can run some queries on the database (you can read more about
[tdbq](https://github.com/tempesta-tech/tempesta/tree/master/db#tempesta-db-query-tool)):
```
# ./tdbq -a info

Tempesta DB version: 0.1.14
Open tables: filter

INFO: records=1 status=OK zero-copy
```
The table `filter` contains all blocked IP addresses.
