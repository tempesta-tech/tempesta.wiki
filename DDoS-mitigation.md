[Tempesta FW](https://github.com/tempesta-tech/tempesta) is an open source hybrid of web
accelerator and firewall specially designed
to be resistant to application layer DDoS attacks. High performance architecture
allows to process usual HTTP floods without any special measures. Meantime,
we constantly develop new filtering mechanisms helping to filter our complex
DDoS attacks.

[Tempesta FW](https://github.com/tempesta-tech/tempesta) automatically generates filtering rules on IP layer, which
drop malicious traffic early:
1. The IP packet is received by the network adapter and quickly verified against
   filtering tables.
1. The HTTP request is immediately parsed in OS's deferred interrupt while the
   data is still hot in CPU caches.
1. The request is analyzed by Frang module responsible for detection of HTTP
   DDoS and web attacks. If the request is classified as malicious, then the
   attacker is blocked at IP layer and all subsequent requests from them are
   blocked at step 1.
1. Otherwise the request is serviced from the cache or forwarded to an upstream
   server according to the established load balancing policy. The web cache and
   filtering database are built on top of Tempesta DB.

![](tfw_arch.png)


## TCP/IP Layer DDoS attacks

[Tempesta FW](https://github.com/tempesta-tech/tempesta) just extends the Linux
TCP/IP stack, so all well known Linux solutions to mitigate DDoS attacks such as
Netfilter, Synproxy and eBPF can
be used to mitigate volumetric DDoS attacks.


### Sockstress

This type of attack uses vulnerabilities in TCP protocol implementation to
utilize network resources of targeted server in attempt to prevent some or
all legitimate clients from being serviced.

There are several methods of sockstress attack. One of the most well-known
method is exploiting of TCP persist timer: in the last packet of the three-way
handshake - attacker sets 0 size of receiver window which means that the
client is unable to receive data, the persist timer on targeted server is
triggered, forcing it to keep the connection alive and periodically probe
the client to check if the window size updated and client can receive data.
In such a way the server will try to send the remaining data, taking up
a limited queue of connections. If the entire queue is occupied by such
malicious connections, the server will start denying service to legitimated
clients.

This kind of attacks can be mitigated using `concurrent_tcp_connections` directive
in [Tempesta FW](https://github.com/tempesta-tech/tempesta)
(see [Frang limit](HTTP-security#frang-security-limits-enforcing-module)), which limit
maximum number of concurrent connections per one client, e.g. 
```
concurrent_tcp_connections 10;
```

## HTTP DDoS attacks

[Tempesta FW](https://github.com/tempesta-tech/tempesta) introduces application layer (L7)
DDoS protection for web applications.
Following sections describe the use cases for several types of DDoS attacks.


### HTTP floods

[Tempesta FW](https://github.com/tempesta-tech/tempesta)
[servers from the cache up to 1.8M HTTP requests per second](HTTP-cache-performance)
on cheapest Xeon CPU, so in most cases you don't need to do any effort to
protect your backend servers against HTTP floods.

[TF fingerprinting](Traffic-Filtering-by-Fingerprints) is an efficient method to
identify and filter application-layer DDoS attacks.

#### HTTP Cookie challenge

However, you can use 
[Sticky session cookies](Sticky-Cookie)
 to quickly block DDoS bots at IP
layer. To do so, just use following configuration line to vhost definition:

```
vhost protected {
  sticky {
    cookie name=__tfw_user_id__ enforce max_misses=10;
  }
}
```

With the configuration [Tempesta FW](https://github.com/tempesta-tech/tempesta) generated cryptographically strong Cookie
value for each client and sends HTTP redirect to the client. [Tempesta FW](https://github.com/tempesta-tech/tempesta) doesn't
forward a HTTP request to a backend without proper Cookie value (or without
Cookie value at all) if `enforce` option is specified. If the amount of HTTP
requests without Cookie value from separate client will exceed specified number
for `max_misses` parameter (10 in our example), such client will be blocked in order
not to spend system resources on malicious traffic. Note that several bot nets, e.g.
[Mirai](https://github.com/jgamblin/Mirai-Source-Code), are able to process the
Cookie challenge.


#### JavaScript challenge

With [JavaScript challenge](Sticky-Cookie#javascript-challenge)
[Tempesta FW](https://github.com/tempesta-tech/tempesta) sends a JavaScript code to a client.
The JavaScript script sets cryptographic Cookie, just like the Cookie challenge,
and pauses a client for a timeout encoded in the Cookie. If a client sends next
HTTP request before expiration of the timeout, max_misses counter will be increased, if
this counter exceeded the limit, then the client will be blocked, otherwise JS challenge
will be restarted.

In comparison with [traditional JS Challenge]( http://kyprizel.github.io/testcookie-nginx-module/)
the Tempesta FW module have significant improvements:
- If bot violates timeouts defined in JS Challenge, it's blocked immediately (max_misses counter
  is equal to one by default, so any violation leads to block).
  Following timeouts enforce bot to make significant delays between requests.
  Thus, [Tempesta FW](https://github.com/tempesta-tech/tempesta) enforces a bot *to significantly decrease requests rate
  lowering the attack efficiency*.
- Sticky Cookie includes timestamp in open and encrypted part of Cookie value,
  so it's not possible either to predict and hardcode Sticky Cookie value in bot
  code nor reuse the same cookie in long term attacks.
- The module blocks bots, not just give decisions, no additional utilities like
  fail2ban are required.
  [Upcoming integration with Frang module](https://github.com/tempesta-tech/tempesta/issues/598)
  (planned for 0.6 release) will extend blocking feature by adding rate limits
  for JS challenge failures.  

The module with the Sticky Cookie rate limiting
([under development](https://github.com/tempesta-tech/tempesta/issues/598) and
planned for upcoming 0.6 release) can block requests from full web stack
botnets.

### iFrames on a busy site

In this type of DDoS attacks an attacker places an iFrame referring to a victim
site on some quite busy resource (the resource can be even from the Top 100).
As the result the victim receives huge traffic from the iFrames. However,
an HTTP request for iFrame always has Referer HTTP header referring the
malicious web site.

You can filter HTTP requests with particular value of Referer header using
following rule for
[HTTP Tables](HTTP-tables):
```
srv_group backend {
    # put all your servers here
}

http_chain {
    hdr "Referer" == "http://badhost.com*" -> block;
    -> backend;
}
```

Such configuration drops all malicious requests in `black_hole` while all
other requests are processed by servers from `backend` group.


### XSS'ed 3rd-party site

An attacker can use an XSS injection against some 3rd-party web site (or many
sites) like
```
<img src="http://victim.com/1.jpg">
<img src="http://victim.com/2.jpg">
<img src="http://victim.com/3.jpg">
    ....
```

Single injection can contain many resources requested from the victim web site.
Thus, every visitor of an XSS'ed web site generates many requests to the victim.
This attack is similar to iFrame attack and can be also mitigated by blocking
particular Referer HTTP headers.

Such requests can generate many 404 error responses from backend server.
[Tempesta FW](https://github.com/tempesta-tech/tempesta) caches such error responses as negative cache entries, so only first
client access to the XSS'ed page reaches backend server and all next requests
are processed on [Tempesta FW](https://github.com/tempesta-tech/tempesta) side, without access to backend server.

The attack can be efficiently mitigated using `http_resp_code_block` as
described in the next section.


### Web cache bypass

[Random URLs](https://blog.sucuri.net/2014/02/layer-7-ddos-blocking-http-flood-attacks.html)
is a popular method to exhaust Web cache by negative cache entries, so valid
client requests can not be serviced from the cache and cause load onto backed
servers. The attack is very similar to
[password crackers](Web-security#password-crackers)
in producing tons of negative responses (however, the responses in this case are
usually for the same URI and do not waste Web cache). You can emulate the attack
with a simple script:
```
$ while :; do wget https://tempesta-tech.com/`echo $RANDOM|md5sum|cut -d' ' -f1` ; done
--2022-01-19 19:10:40--  https://tempesta-tech.com/539e03f8562fd7a8caadd279773d98d1
Resolving tempesta-tech.com (tempesta-tech.com)... 93.115.28.125
Connecting to tempesta-tech.com (tempesta-tech.com)|93.115.28.125|:443... connected.
HTTP request sent, awaiting response... 404 Not Found
2022-01-19 19:10:41 ERROR 404: Not Found.

--2022-01-19 19:10:41--  https://tempesta-tech.com/53f0b30938a84afa5da4f6022ec8dc20
Resolving tempesta-tech.com (tempesta-tech.com)... 93.115.28.125
Connecting to tempesta-tech.com (tempesta-tech.com)|93.115.28.125|:443... connected.
HTTP request sent, awaiting response... 404 Not Found
2022-01-19 19:10:41 ERROR 404: Not Found.

....
```

It's recommended to use the same
[Frang limit](HTTP-security#frang-security-limits-enforcing-module)
to mitigate such kind of attacks, e.g.

```
frang_limits {
    ip_block 0;

    http_resp_code_block 401 403 100 10;
}

block_action attack reply;
block_action error reply;
```

Note that we use `ip_block` to block the attacker IP address and not to allow
their requests to reach the upstream server. Also we used relatively high limit
of 100 bad requests per 10 seconds to not to false positive on a valid users.

With this configuration the script above will firstly show 403 generated by
[Tempesta FW](https://github.com/tempesta-tech/tempesta) and next the script hangs on TCP connection, when the IP address
is blocked by [Tempesta FW](https://github.com/tempesta-tech/tempesta):
```
--2022-01-19 19:10:43--  https://tempesta-tech.com/91ae5ed6072b4bdaaeb5160534730cb3
Resolving tempesta-tech.com (tempesta-tech.com)... 93.115.28.125
Connecting to tempesta-tech.com (tempesta-tech.com)|93.115.28.125|:443... connected.
HTTP request sent, awaiting response... 403 Forbidden
2022-01-19 19:10:43 ERROR 403: Forbidden.

--2022-01-19 19:10:43--  https://tempesta-tech.com/4bc56b881af7d4d0cbdc367e16daac8d
Resolving tempesta-tech.com (tempesta-tech.com)... 93.115.28.125
Connecting to tempesta-tech.com (tempesta-tech.com)|93.115.28.125|:443...

^C
```

### Slow HTTP 

In this kind of attack the attacker tries to keep many connections to the target web
server, sending through these connections partial HTTP requests - requests in small
pieces with large timeouts. In this case server is forced to keep such connections
open, spending its resources and waiting for the rest of the data. If the transfer
rate is very low, affected server will fill up its concurrent connections pool and
begin to deny the legitimate clients.

To mitigate slow HTTP attacks [Tempesta FW](https://github.com/tempesta-tech/tempesta) provides several possibilities via special
configuration directives (see
[Frang connection timeout limits](HTTP-security#frang-security-limits-enforcing-moduley/#connection-level-limits)
and [Keep-alive timeout](Handling-clients/#keep-alive-timeout)):
* Limit the chunks count of header and/or body of HTTP message to minimal reasonable
value: `http_header_chunk_cnt` and `http_body_chunk_cnt` directives respectively are
intended for this purpose.
* Limit maximum time for receiving header and/or body of HTTP message: `client_header_timeout`
and `client_body_timeout` directives respectively. When we receive the first block of the request
header or body, we remember the time when it was received. When the next block arrives, we check
the time of its arrival and if the waiting timeout exceeds the specified one, we drop the request.
We have no special timers to drop the request when timeout is exceeded because it is very expensive
to have timer for each request especially in kernel space. 
* Limit maximum time between sending of server's HTTP responses: `keepalive_timeout`
directive; also this limit will effectively drop idle TCP connections, which is not used
for sending/receiving HTTP traffic at all.

Example might look as follows:
```
frang_limits {
    http_header_chunk_cnt 10;
    http_body_chunk_cnt 30;
    client_header_timeout 10;
    client_body_timeout 25;
}
keepalive_timeout 50;
```

### HTTP/2 Floods

There are many types of HTTP/2 floods:

* [Made You Reset (CVE-2025-8671)](https://kb.cert.org/vuls/id/767506)
* [HTTP/2 Rapid Reset ( CVE-2023-44487)](https://www.cisa.gov/news-events/alerts/2023/10/10/http2-rapid-reset-vulnerability-cve-2023-44487)
* [Reset Flood (CVE-2019-9514)](https://kb.cert.org/vuls/id/605641/)
* [CONTINUATION frames attack (CVE-2024-2758)](https://www.kb.cert.org/vuls/id/421644)
* [Ping Flood (CVE-2019-9512)](https://kb.cert.org/vuls/id/605641/)
* [Reset Flood (CVE-2019-9514)](https://kb.cert.org/vuls/id/605641/)
* [Settings Flood (CVE-2019-9515)](https://kb.cert.org/vuls/id/605641/)

Tempesta FW limits the rate control frames with small values by default.
The rate limits are adjustable in [configuration file](HTTP-security/#http2-control-frames-flood-protection).

Reference
[The ‘Made You Reset’ HTTP/2 DDoS Attack: Analysis and Mitigation](https://tempesta-tech.com/blog/made-you-reset-http2-ddos-attack-analysis-and-mitigation/)
for the details on the HTTP/2 flood attacks, the internal Tempesta FW mitigation
strategies and configuration and monitoring details.

### HTTP/2 Bomb

Tempesta FW is not vulnerable to the [HTTP/2 Bomb](https://github.com/califio/publications/tree/main/MADBugs/http2-bomb) vulnerability. The attack is mitigated by built-in limits on HTTP/2 header processing.

The number of HTTP headers is restricted by the [http_header_cnt](https://github.com/tempesta-tech/tempesta/wiki/HTTP-security) setting, while the total size of all headers is limited by [http_max_header_list_size](https://github.com/tempesta-tech/tempesta/wiki/Handling-clients#max-header-list-size). These limits are applied to all decoded headers, regardless of whether they originate from the HPACK static table, the dynamic table, or are transmitted as literal header fields.
These limits prevent excessive header expansion and protect Tempesta FW from the conditions exploited by HTTP/2 Bomb.

In addition, the [client_mem](https://github.com/tempesta-tech/tempesta/wiki/HTTP-security#client_mem) directive is used as an extra mitigation mechanism by limiting memory consumption on a per-client basis and helps protect against memory exhaustion attacks.

## Targeted DDoS attacks

A targeted DDoS attack is designed specially for a particular victim, so some
protection techniques such as Cookie or JavaScript challenges can be
efficiently evaded by DDoS bots. DDoS agents can implement ad-hoc solution
to bypass the protection, e.g. if an agent doesn't have a JavaScript engine it
still can parse Cookies and/or JavaScript/HTML code in some very simple way,
just to find expected tokens, and generate required output.

To mitigate such kind of DDoS attacks we use application performance monitoring
(APM) accounting ratio of HTTP requests to responses from backend servers.
The classification logic is
[planned](https://github.com/tempesta-tech/tempesta/issues/488)
for next 1.0 release.


## Whitelist traffic from Web Search Engines

Frang and especially Sticky Cookie modules may significantly impact user
experience and the site availability for search engines, so
IP addresses which should not be impacted by DDoS protection modules can be
[whitelisted](Handling-clients#whitelist-marks).

