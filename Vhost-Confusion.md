Tempesta provides multiple ways to make a routing decision for incoming request.
Situation, when a request is sent to wrong backend server is called Virtual host
confusion, and usually happens due to misconfiguration or misimplementation of
security checks. [An article from Black Hat conference](http://bh.ht.vc/vhost_confusion.pdf)
addresses the issue. Here in Tempesta we are working to deliver the best
implementation in terms of performance and security, but some attention from
administrator is required to provide the best configuration.


# Confusion on HTTP layer

## HTTP routing rules

Every incoming request is matched against
[HTTP Tables](https://github.com/tempesta-tech/tempesta/wiki/HTTP-tables).
HTTP table rules are very flexible, and multiple sources can be used to provide a
routing decision: any header content, uri content, NetFilter marks, cookies.
Since all rules are tried one-by-one, it's recommended to split the rules into
separate chain levels and group them by their meaning. Mixing all the possible
rules in a single table can not only reduce performance, but also makes
configuration support more time consuming. E.g. if a current set of the rules
in a table was optimised to provide faster filtering and virtual host matching,
addition or deletion a single virtual host will require a review of the full
table.

Instead we recommend the following HTTP tables structure:
1. Pre-routing filtering table: a set of rules to mitigate attacks targeted on
   the installation in whole, and to filter unwanted requests as early as
   possible. This filter will be applied to every incoming request.
2. Routing table: a set of rules to find a target virtual host for incoming
   request, and to provide a next level table. The set should provide high level
   decision, not allowing to confuse requests to different virtual hosts.
   E.g. this table can find a next level table by authority (host) described
   in the request.
3. Post-routing set of tables: once routing decision is done, a set of rules
   can be used to filter malicious requests, or to provide more precise routing,
   such as A/B testing, user groups isolation, and spliting single service into
   different virtual hosts. This set of tables can be considered as per-vhost
   set of rules.

Example:
```
vhost tempesta-tech.com {
    ...
}
vhost example.com {
    ...
}

# Virtual host rules with fine-grade filtering.
http_chain tempesta {
    host == "beta.tempesta-tech.com" -> tempesta_beta;
    host != "tempesta-tech.com"  -> block;
    hdr "X-Custom-Bar-Hdr" == "*"  -> mark = 4;
    -> tempesta-tech.com;
}

http_chain example {
    mark == 2 -> block;
    -> example.com;
}

# Primary Routing chain
http_chain routing {
    host == "*tempesta-tech.com"  -> tempesta;
    host == "example.com"     -> example;
    -> block;
}

# Pre-routing chain
http_chain {
    # Mitigate incoming referer attack as early as possible
    hdr "Referer" == "http://badhost.com*" -> block;
    # And then do a routing:
    -> routing;
}
```

Example of configuration, that allows virtual host confusion:
```
vhost vh1 {
    ...
}
vhost vh2 {
    ...
}

<... A lot of other virtual hosts are listed here. ...>

http_chain {
    hdr "Cookie" == "secret_cookie=*" -> vh1;
    host == "example.com"     -> vh2;
    <... A lot of other host match rules are listed here. ...>
    host == "site.com"        -> vh1;
    -> block;
}
```

In this scenario, all requests with the specified cookie will be forwarded to
the virtual host `vh1`. This rule is a short path rule to jump over a lot of
`host` matches and chose the target virtual host a bit faster, and it allows
virtual host confusion, even requests with the host `example.com`, but with a
matching cookie will be routed to a wrong virtual host.


# Confusion on TLS layer

When a client connects to a Web server using TLS connections, it usually sets an
SNI TLS extension header to identify requested server. If attacker has a server
behind the same proxy as a good client, or at least can upload malicious content
in the same area, it may try to trigger a virtual host confusion attack.
Since reverse proxies or CDNs rather often use a multi domain certificates,
an attacker may force user to trust his content, like it is origin one.
To prevent the attack, HTTP proxy must validate matching of SNI in the TLS
connection and authority inside HTTP request.

The [Frang Tempesta module](https://github.com/tempesta-tech/tempesta/wiki/HTTP-security),
has a special limit used for that aim.
```
frang_limits {
    http_host_required;
}
```

The limit provides following restriction, if some of them doesn't meet, then
client connection will be blocked:
- every HTTP request must declare requested `host` (authority). A header `Host`
  in HTTP/1 and both `:authority` and `Host` in HTTP/2 can be used for that;
- Requested authority must not be an IP v4/v6 address;
- Authority can also be listed inside uri, in this case, both must be equal;
- Port, requested in authority, must be equals TCP port, where request was received;
- SNI in TLS connection must be equal to the requested authority.

Frang limits are disabled by default.

Another possibility to force a virtual host confusion on TLS layer - is to
exploit TLS session resumption via session tickets or via session cache.
Attacker may exploit virtual host confusion on HTTP layer, by sending client a
malicious link. Because of skipped certificate checks client may start to
trust attackers server like it is a good server behind the same proxy, that client
recently connected to. TempestaFW doesn't provide a session cache, and tickets
contains attribution to the requested SNI, so the resumption won't take place
in this scenario.

This option is always on and can't be disabled.
