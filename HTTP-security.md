# Frang security limits enforcing module

**Frang** is an internal Tempesta module for enforcing security limits to
prevent Web attacks and mitigate HTTP(S) (D)DoS attacks. It uses static
limiting and checking of ingress HTTP requests.
The main portion of it's logic is at HTTP layer, so it's recommended that
*ip_block* option (enabled by default) is used to block malicious users
at IP layer.

Frang has a separate section in the configuration file, *"frang_limits"*.
The list of available options:

* **ip_block** - if the option is switched on, then Frang will add IP
addresses of clients who reaches the limits to ```filter_db``` table,
so that the clients traffic will be dropped much earlier.
See also [Filter](#filter) section.

* **request_rate** - maximum number of requests per second from a client;

* **request_burst** - maximum number of requests per fraction of a second;

* **connection_rate** - maximum number of connections per client;

* **connection_burst** - maximum number of connections per fraction of a second;

* **concurrent_connections** - maximum number of concurrent connections per
client;

* **client_header_timeout** - maximum time for receiving the whole HTTP
message header of incoming request;

* **client_body_timeout** - maximum time for receiving the whole HTTP message
body of incoming request;

* **http_uri_len** - maximum length of URI part in a request;

* **http_field_len** - maximum length of a single HTTP header field of
incoming request. This limit is helpful to prevent
[HTTP Response Splitting](http://projects.webappsec.org/w/page/13246931/HTTP-Response-Splitting)
and other attacks using arbitrary injections in HTTP headers;

* **http_body_len** - maximum length of HTTP message body of incoming request;

* **http_header_cnt** - maximum number of HTTP header in a HTTP message;

* **http_header_chunk_cnt** - limit number of chunks in all headers for HTTP
request;

* **http_body_chunk_cnt** - limit number of chunks for HTTP request body;

* **http_host_required** - require presence of `Host` header in a request;

* **http_ct_required** - require presence of `Content-Type` header in a request;

* **http_ct_vals** - the list of accepted values for `Content-Type` header;

* **http_methods** - the list of accepted HTTP methods (see
  [OWASP recomendations](https://www.owasp.org/index.php/Test_HTTP_Methods_%28OTG-CONFIG-006%29#Summary));

* **http_resp_code_block** - the list of HTTP response codes followed by the limit
 of such responses in a time frame in seconds as the last parameter.
 See [Password crackers section](https://github.com/tempesta-tech/tempesta/wiki/Web-security#password-crackers)
 for an example;

Various back end servers may differ in interpretation of certain aspects of
the standards. Some may follow strict standards, whereas others may allow a
more relaxed interpretation. An example of this is the `Host:` header field.
It must be present in all HTTP/1.1 requests. However, the `Host:` field value
may be empty in certain cases. Nginx is strict about that, while Apache allows
an empty `Host:` field value in more cases. This can present an opportunity
for a DoS attack. Frang's **http_host_required** option should be used in this
case. That would leave handling of the `Host:` header field to Tempesta.
Invalid requests would be denied before they reach a back end server.

Besides *"frang_limits"* section, security limits can be specified inside 
`location` directives to apply them for particular URLs and for particular
virtual hosts (for details see [Virtual hosts and locations](https://github.com/tempesta-tech/tempesta/wiki/Virtual-hosts-and-locations) and [Local HTTP security limits](https://github.com/tempesta-tech/tempesta/wiki/Virtual-hosts-and-locations#local-http-security-limits)).


# Custom character sets

Following configuration options define allowed character sets in various HTTP
fields:

* **http_uri_brange** - URI path. Note that Accept and Referer headers are also
  verified by the characters set.

* **http_token_brange** - each header field value defined with 'token' by RFC
  7230, e.g. unknown for Tempesta FW HTTP methods and HTTP headers, Connection
  or Transfer-Encoding extension values, Cookie name (note that value is
  processed with its own alphabet `http_cookie_brange`), E-Tag value.

* **http_qetoken_brange** - 'token' with DQUOTE and '=', e.g. Cache-Control,
  Pragma, and Keep-Alive headers extension values.

* **http_nctl_brange** - 'non-control characters' for generic filed values
  defined by RFC 7230 Apendix B and RFC 5234 Apendix B.1. Currently used for
  HTTP date headers, such as Expires, Date, Last-Modified, and
  If-Modified-Since, extension values only.

* **http_xff_brange** - X-Forwarded-For Node ID defined by RFC 7239.

* **http_cookie_brange** - Cookie header values.

* **http_ctext_vchar_brange** - 'ctext | VCHAR' headers, e.g. User-Agent.

Syntax for the directives is:
```
http_XXX_brange RANGES
```
, where `RANGES` is a list of space separated ranges (integers in range [0-255])
or integers for single characters. Hex and decimal encodings are accepted.
Example:
```
http_uri_brange 0x2f 0x61-0x7a 48 0x2A;
```


# HTTP Strict Transport Security (HSTS)

[HTTP Strict Transport Security (HSTS)](https://en.wikipedia.org/wiki/HTTP_Strict_Transport_Security)
is defined in ([RFC 6797](https://tools.ietf.org/html/rfc6797)) and can be
implemented just by adding `Strict-Transport-Security` header to a required
vhost or location:
```
resp_hdr_set Strict-Transport-Security "max-age=31536000; includeSubDomains"
```



# Filtering

Let's see a simple example to understand Tempesta filtering.

Run Tempesta FW with Frang configured and put some load onto the system
to make Frang generate a blocking rule:
```
$ dmesg | grep frang
[tempesta] Warning: frang: connections max num. exceeded for ::ffff:7f00:1: 9 (lim=8)
```
`::ffff:7f00:1` is IPv4 mapped loopback address 127.0.0.1. Frang's rate limiting
calls the filter module that stores the blocked IPs in Tempesta DB, so now we
can run some queries on the database (you can read more about
[tdbq](https://github.com/tempesta-tech/tempesta/tree/master/tempesta_db#tempesta-db-query-tool)):
```
# ./tdbq -a info

Tempesta DB version: 0.1.14
Open tables: filter

INFO: records=1 status=OK zero-copy
```
The table `filter` contains all blocked IP addresses.
