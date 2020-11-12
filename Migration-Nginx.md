# Converting NGINX configuration to Tempesta configuration


## Enabling Session Persistence

NGINX supports
[three methods](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/#enabling-session-persistence)
of configuring session persistence: **Sticky Cookies**,
**Sticky routes**, and **sticky learn** method. Tempesta doesn't support sticky
routes, but it supports two other methods.

While session persistence in NGINX is configured inside of `upstream` block,
which defines a server group for load balancing, in Tempesta
[session persistence](https://github.com/tempesta-tech/tempesta/wiki/Sticky-Cookie)
is configured as `sticky` block inside of named virtual server (`vhost`) block
or at top-level for implicit default virtual server.

**Sticky Cookie** configuration can be migrated as follows:

NGINX:
```
upstream backend {
    server 192.168.0.1;
    server 192.168.0.2;

    sticky cookie srv_id expires=1h domain=.example.com path=/;
}
```

Tempesta:
```
srv_group backend {
    server 192.168.0.1;
    server 192.168.0.2;
}

vhost example.com {
    proxy_pass backend;
    sticky {
        cookie name=srv_id options="expires=1h; domain=.example.com" path=/;
        sticky_sessions allow_failover;
        sess_lifetime 60;
    }
}
```

In Tempesta **sticky cookie** contains cryptographily strong hash string,
depends on client properties, and is unique for every HTTP session. The primary
sicky cookie aim is to provide cookie challenge, which is still can be used to
filter simplest botnet traffic. String from `options` parameter is passed inside
'set-cookie' header to provide additional lifetime and security hints for a
clients browser.

The directive `sticky_sessions` allows Tempesta to use the cookie value to pin
HTTP sessions to specific servers. Option `allow_failover` for the directive
allows to permanently re-pin the session to another server in group if original
one goes offline.

`sess_lifetime` directive controls how long the session is stored in Tempesta's
session cache. Longer live of sessions allows to maintain session persistence
across several TCP connection live times.

Since Tempesta's sticky cookie contains strong hashing, client can't generate
a valid cookie on it's own, and force Tempesta to follow his choice of backend
server.

**Sticky learn** method can be migrated in the same way:

NGINX:
```
upstream backend {
   server 192.168.0.1;
   server 192.168.0.2;
   sticky learn
       create=$upstream_cookie_examplecookie
       lookup=$cookie_examplecookie
       zone=client_sessions:1m
       timeout=1h;
}
```

Tempesta:
```
srv_group backend {
    server 192.168.0.1;
    server 192.168.0.2;
}

vhost example.com {
    proxy_pass backend;
    sticky {
        learn name=backend_cookie_name;
        sticky_sessions allow_failover;
        sess_lifetime 60;
    }
}
```

Unlike in sticky cookie, with **sticky learn** Tempesta "learns" from
'set-cookie' response header which backend server created a session identifier
for a client and then uses this information to route future requests in this
HTTP session to the origin backend server.


## DDoS Mitigation


### Limiting Access to Proxied HTTP Resources

Using NGINX it is [possible to limit](https://docs.nginx.com/nginx/admin-guide/security-controls/controlling-access-proxied-http/):

* The number of connections per key value (for example, per IP address)
* The request rate per key value (the number of requests that are allowed to
be processed during a second or minute)
* The download speed for a connection

With NGINX it's required to create a separate key-value shared cache.
The key can contain text, variables, and their combination. Every request is
mathed through the shared cache, which describes long-living entities such as
connections or sessions, and blocked if the limit is reached.

Security events are logged to a file, and external programs parse it to block
malicious clients.

E.g. connection and request rate limits can be configured in NGINX within
`server {}`, `location {}`, or `http {}` context with the
following syntax:
```
http {
    limit_conn_zone $binary_remote_addr zone=addr:10m;
    limit_req_zone $binary_remote_addr zone=one:10m rate=1r/s;

    server {
        limit_conn addr 1000;
        imit_req zone=one;
    }
}
```

Tempesta has [wider set of limits](https://github.com/tempesta-tech/tempesta/wiki/HTTP-security),
it supports both connection and request rate limits, but lacks download speed
limit. The limits in Tempesta are split into two groups: connection-level and
message-level limits. Connection-level limits are checked target virtual server
is defined. On that level HTTP parser was not invoked yet and target virtual
server is not yet known. Connection and request rate limits are examples of
such limits. All connections with the same client IP address use the same
context for the limits.

Another group, message-level limits, validated once target virtual servers
and locations are already known.

Connection-level limits can be defined only at top-level context, while
message-level limits are defined either in virtual server or in location context.
The limits are defined under `frang_limits` [section](https://github.com/tempesta-tech/tempesta/wiki/HTTP-security).

Unlike NGINX, Tempesta maintains inmemory database of blocked IP addresses, and
the blocked addresses are forwarded to iptables to block the malicious clients
as soon as possible. This is described by `ip_block` directive.

The configuration above can be migrated to the following:
```
frang_limits {
    concurrent_connections 1000;
    request_rate 1;
    ip_block;
}
```


## Migrating from testcookie module

An [external testcookie-nginx-module module by kyprizel](https://kyprizel.github.io/testcookie-nginx-module/)
provides cookie and JavaScript challenge to mitigate various DDoS attacks.
With it challenge cookies can be set using different methods:
* "Set-Cookie" + 302/307 HTTP Location redirect,
* "Set-Cookie" + HTML meta refresh redirect,
* Custom template, JavaScript can be used here.

Tempesta supports both cookie and JavaScript challenges, and it's possible to
configure custom HTML and JavaScript templates.
[Sticky cookie](https://github.com/tempesta-tech/tempesta/wiki/Sticky-Cookie)
can be used as a basic sticky challenge. `js_challenge` directive will harden
the challenge, so only clients, that support JavaScript, can pass it.


Typical testcookie-nginx-module module configuration:
```
http {
    testcookie_name BPC;
    testcookie_max_attempts 3;

    testcookie_secret keepmesecret;

    testcookie_redirect_via_refresh on;
    testcookie_refresh_template '<html_template_content>';

    server {
        listen 80;
        server_name test.com;

        testcookie on;
        proxy_pass http://127.0.0.1:80;
    }
}
```

can be converted to the following Tempesta configuration:
```
sticky {
    cookie name=BPC enforce max_misses=3 timeout=3;

    secret keepmesecret;

    js_challenge resp_code=503 delay_min=1000 delay_range=1000
                 delay_limit=3000 /etc/ddos_redirect.html;
}

server 127.0.0.1:80;
```
