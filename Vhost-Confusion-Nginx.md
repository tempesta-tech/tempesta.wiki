TempestaFW provides multiple ways to make a routing decision for incoming request.
Situation, when a request is sent to wrong backend server is called Virtual host
confusion, and usually happens due to misconfiguration or misimplementation of
security checks. [An article from Black Hat conference](http://bh.ht.vc/vhost_confusion.pdf)
addresses the issue.

However, the original research took place in 2014, and this article address the
same cases but instead checks current state of the problem.


# Pre-configuration

## Generate multi domain certificate

First, create a self-signed multi domain certificate, create a file `key.conf`:

```
[req]

distinguished_name = req_distinguished_name
req_extensions = v3_req
prompt = no

[req_distinguished_name]

C = US
O = Tempesta Tech., Ltd.
CN = tempesta-tech.com

[v3_req]

keyUsage = nonRepudiation, digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[ alt_names ]
DNS.1 = *.app.tempesta-tech.com
DNS.2 = *.wiki.tempesta-tech.com
```

And generate a private key and a certificate:
```
openssl req -x509 -new -nodes \
    -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout tfw-root.key \
    -config key.conf -extensions 'v3_req' \
    -out tfw-root.pem
```

Now the certificate can be validated:
```
openssl x509 -text -in tfw-root.crt
```

It will contain a section:
```
            X509v3 Subject Alternative Name:
                DNS:*.app.tempesta-tech.com, DNS:*.wiki.tempesta-tech.com

```


## Generate resources for virtual hosts

Since virtual host confusion is evaluated, different resources must be created
for each virtual host and must be easily distinguished from each other. E.g.:
```
$ sudo cat /srv/http/root/index.html
<html>
<link rel="icon" href="data:;base64,iVBORw0KGgo=">
<body>
<p></p>&nbsp;<p></p>
<h2 align='center'>
HELLO WOLD  ROOT domain!
</h2>
<p></p>&nbsp;<p></p>
</body>
</html>


$ sudo cat /srv/http/wiki/index.html
<html>
<link rel="icon" href="data:;base64,iVBORw0KGgo=">
<body>
<p></p>&nbsp;<p></p>
<h2 align='center'>
HELLO WOLD  WIKI domain!
</h2>
<p></p>&nbsp;<p></p>
</body>
</html>
```


# Vhost confusion scenarios and their current state

## TCP layer confusion

Two virtual hosts are existing in the same configuration, but configured on
different listen ports.

```
events {
    worker_connections 1024;
}

http {
    # Virtual Host #1
    server {
        listen              192.168.122.12:443 ssl default_server;
        server_name         tempesta-tech.com;
        ssl_certificate     tfw-root.pem;
        ssl_certificate_key tfw-root.key;

        root /srv/http/root/;
    }

    # Virtual Host #2
    server {
        listen              192.168.122.13:443 ssl;
        server_name         wiki.tempesta-tech.com;
        ssl_certificate     tfw-root.pem;
        ssl_certificate_key tfw-root.key;

        root /srv/http/wiki/;
    }
}
```

In this configuration, different IP addresses are used to isolate different
domains from each other. Original article described an issue, when no real port
isolation happened, and both virtual hosts can be served on any listed IP address.
Now situation differ: isolation is more strict and each listed address can serve
only virtual hosts configured on that address.

But now neither SNI TLS extension nor host header can affect virtual host routing.
If a server receives request on `192.168.122.12:443`, it will be forwarded on
virtual host #1, even if SNI and host header explicitly request `wiki.tempesta-tech.com`
host name. And vice versa.


If virtual hosts are configured on the same IP, but on different ports, client
is required to provide exact port in `Host` header to reach desired server.
Configuration is below:

```
events {
    worker_connections 1024;
}

http {
    # Virtual Host #1
    server {
        listen              443 ssl default_server;
        server_name         tempesta-tech.com;
        ssl_certificate     tfw-root.pem;
        ssl_certificate_key tfw-root.key;

        root /srv/http/root/;
    }

    # Virtual Host #2
    server {
        listen              444 ssl;
        server_name         wiki.tempesta-tech.com;
        ssl_certificate     tfw-root.pem;
        ssl_certificate_key tfw-root.key;

        root /srv/http/wiki/;
    }
}
```

In this case situation is absolutely the same: only listen address is used to
build a routing decision and both `Host` header and SNI extension values are
ignored.

Since target IP address and port are not authenticated by TLS, if an attacker
can redirect victim's traffic, it can steal it's request with cookies and other
important information. If both servers, attacker's and the good one use the
same certificate (common on cloud installations), a client browser won't be
able to spot the attack.

The TCP-level confusion is not reproduced in Tempesta. Although port and IP-address
isolation is not yet supported, explicit definition of `http_chain` directive
is required, and always evaluated for every request, when multiple virtual hosts
are defined. `Block` as default routing action also mitigates incorrect
virtual host matching. Even if it's not listed in `http_chain`, it's appended
implicitly to a  main chain.

For the same behaviour in Nginx, it's required to add explicit virtual `server`
with empty `server_name` and `return 4xx` directive.


## TLS layer confusion

With TLS layer confusion, the TLS session cache or TLS session tickets might be
confused when a previously opened TLS session with one virtual host can be
resumed with other virtual host. Only TLS tickets was tested. Configuration
was used as follows:

```
events {
    worker_connections 1024;
}


http {
    # Virtual Host #1
    server {
        listen              443 ssl default_server;
        server_name         tempesta-tech.com;
        ssl_certificate     tfw-root.pem;
        ssl_certificate_key tfw-root.key;
        ssl_session_tickets on;

        root /srv/http/root/;
    }

    # Virtual Host #2
    server {
        listen              443 ssl;
        server_name         wiki.tempesta-tech.com;
        ssl_certificate     tfw-root.pem;
        ssl_certificate_key tfw-root.key;
        ssl_session_tickets on;

        root /srv/http/wiki/;
    }
}
```

At the first sight no virtual host confusion was happen: real browser requests
to `tempesta-tech.com` and `wiki.tempesta-tech.com` use different entries
from TLS connection cache on client side, so different TLS tickets and session
identifiers for resumption are sent to the server. But it mostly explained by
efforts on the client side.

With more synthetic scenario, it's possible to manually extract master key and
ticket data from one connection, and reuse it in another connection with
a different SNI value. With configuration above the session is successfully
resumed. Although attack is hard to reproduce with current browsers and looks
quite synthetic, attacker may still exploit implementation mistakes in client
code to force client to resume a session with untrusted server.
Source code of such scenarios are listed in
[functional tests](https://github.com/tempesta-tech/tempesta-test/blob/6df30c5c253b6cffe444a7597c821c9f3570167a/tls/test_tls_tickets.py#L147)
for TempestaFW.

Nginx can't be configured to mitigate attack entirely. TempestaFW directly
manipulates TLS ticket content. TLS server name and client IP address are always
added into TLS ticket data thus tickets can't be shared between clients or
reused for different TLS server names. TempestaFW also has an `http_host_required`
Frang directive to [check](https://github.com/tempesta-tech/tempesta/wiki/Vhost-Confusion#confusion-on-tls-layer)
that requested TLS server name and HTTP host header has the same value.
Such configuration prevents both accident and intentional confusion of TLS
layer.


# Tracking misconfigurations

Nginx configuration contains multiple files which can be included to each other.
Of course it gives a lot of flexibility in configuration. But resulting HTTP
routing rules are built implicitly from many files, and it's harder
to track the HTTP confusions. TempestaFW uses a single configuration file, which is
less flexible, but explicit routing rules are easier to debug and understand.
Thing get more easier, if filtering and routing rules are split into separate
lists, see [Virtual host confusion article](https://github.com/tempesta-tech/tempesta/wiki/Vhost-Confusion#http-routing-rules)
