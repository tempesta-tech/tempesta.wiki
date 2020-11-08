# Compatibility

Tempesta TLS supports TLS 1.2 only and TLS 1.3 is
[going](https://github.com/tempesta-tech/tempesta/issues/1031) to be implemented
soon. Any SSL versions as well as old TLS versions such as 1.0 and 1.1 aren't
supported. Insecure features commented in
[RFC 2525](https://tools.ietf.org/html/rfc7525) are also gone: compression,
renegotiations
([Triple Handshakes and Cookie Cutters: Breaking andFixing Authentication over TLS](https://hal.inria.fr/hal-01102259/file/triple-handshakes-and-cookie-cutters-oakland14.pdf)
describes attacks using TLS renegotiations), non-ephemeral key exchanges, weak ciphers
like RC4 and DES and hashes like MD5 truncated HMAC, and so on.

## Supported ciphersuites

* ECDHE-ECDSA-WITH-AES-128-GCM-SHA256
* ECDHE-ECDSA-WITH-AES-256-GCM-SHA384
* ECDHE-ECDSA-WITH-AES-256-CCM
* ECDHE-ECDSA-WITH-AES-256-CCM-8
* ECDHE-ECDSA-WITH-AES-128-CCM
* ECDHE-ECDSA-WITH-AES-128-CCM-8
* ECDHE-RSA-WITH-AES-128-GCM-SHA256
* ECDHE-RSA-WITH-AES-256-GCM-SHA384
* DHE-RSA-WITH-AES-256-GCM-SHA384
* DHE-RSA-WITH-AES-128-GCM-SHA256
* DHE-RSA-WITH-AES-256-CCM
* DHE-RSA-WITH-AES-256-CCM-8
* DHE-RSA-WITH-AES-128-CCM
* DHE-RSA-WITH-AES-128-CCM-8

During a TLS handshake Tempesta TLS picks the first ciphersuite from the list
which is also present in the ClientHello list.

ECDHE and ECDSA algorithms are the most optimized, so we recommend to use
`ECDHE-ECDSA` ciphersuites. At the moment, the RSA algorithm isn't performance
optimized, so we recommend to avoid it (RSA is the subject for performance
optimization is task https://github.com/tempesta-tech/tempesta/issues/1335).

## Supported elliptic curves

At the moment we support only 2 NIST curves (short Weierstrass):

* secp256r1 (prime256v1)
* secp384r1

`secp256r1` is the most performance optimized and recommended for usage.
Support of `Curve25519` (Montgomery) and `Curve448` (Edwards) is the subject
for the task https://github.com/tempesta-tech/tempesta/issues/1335 .


# Configure TLS/SSL

TempestaFW allows the use of TLS-encrypted HTTP connections (HTTPS).
HTTPS traffic is terminated on TempestaFW. Backend servers always receive
unencrypted traffic.

First configure TLS listening ports by adding `proto=https` option for the `listen`
[directive](https://github.com/tempesta-tech/tempesta/wiki/Handling-clients#listening-address).

Example:
```sh
listen 443 proto=https;
```

Then add public certificate and the private key to configuration.
[PKCS#12](https://en.wikipedia.org/wiki/PKCS_12) format isn't supported, please
use OpenSSL command line tool to convert file formats if you want to store
certificates in PKCS#12.

Certificates can be defined on per-vhost basis or at global level. Up to 8
certificates can be defined for each vhost.

To configure certificates for specific vhost, insert directives
`tls_certificate` -- path to file with public certificate;
`tls_certificate_key` -- path to file with private key;
inside `vhost` section. The directives can be listed multiple times to configure
multiple possible certificates. Note, that certificates based on elliptic curves
provide better performance and less CPU consumption that RSA ones. It is
recommended to place certificates based on elliptic curves before RSA ones in
certificate list, because certificates are tried one-by-one.
```sh
vhost tempesta-tech.com {
    tls_certificate /path/to/tfw-root.crt;
    tls_certificate_key /path/to/tfw-root.key;

    tls_certificate /path/to/other/tfw-root.crt;
    tls_certificate_key /path/to/other/tfw-root.key;
}
```
Directive `tls_certificate` must be always followed by `tls_certificate_key`
directive. If the confition is broken the syntax error will be thrown. Once both
are described, certificate is parsed and loaded into Tempesta. If an error
happens, configuration process will be aborted and line number of the
certificate coused error will be printed in the error message.

Same syntax is used to describe certificates at the top level of the
configuration file, the certificates will be applied to implicit `default` vhost
then:
```sh
tls_certificate /path/to/tfw-root.crt;
tls_certificate_key /path/to/tfw-root.key;

tls_certificate /path/to/other/tfw-root.crt;
tls_certificate_key /path/to/other/tfw-root.key;
```

To chose the most suitable certificate for a new TLS connection Tempesta
extracts
[Server Name Indication](https://en.wikipedia.org/wiki/Server_Name_Indication)
and information about supported algorithms from `ClientHello` message.

Server name extracted from the SNI extension in the `ClientHello` is compared
across vhosts names defined in configuration file. If match is found that
vhost is used, otherwise connection is rejected. If client doesn't send SNI,
then default vhost is used.

Server name in the SNI extension in the `ClientHello` message must conform
one of the vhost names defined in the configuration file, otherwise connection
will be rejected. If no TLS certificates is configured for target vhost,
`default` vhost is chosen as a fallback option.

If client doesn't send SNI extension, then target server name
is not specified and the connection is established to `default` vhost.

E.g. if client requests server name `example.com`, vhost name `example.com`
will be chosen for that connection. If vhost `example.com` doesn't exist in
the configuration incoming TLS connection will be rejected.

After vhost is determined, Tempesta tries certificates defined for that vhost
one-by-one and chooses the first matching client abilities. Thus more preferable
certificates should be defined first.

> Note, although vhost is chosen for the TLS connection at establishing stage,
it doesn't affect request distribution and doesn't replace `http_chain` directive.

The `tls_match_any_server_name` directive can be defined for the `default`
vhost to match unknown server names to `default` vhost:
```sh
tls_match_any_server_name;
```

## Example configurations

**Example 1.** Multiple vhosts are defined in the configuration, each has its
own certificate. If a client requests server names `example.com`, `library.com`
or `store.com`, TLS connection is established. If client doesn't send SNI
extension, TLS connection is rejected.

```sh
listen 443 proto=https;
listen 80;

srv_group sg1 {
    server 127.0.0.1:8080;
}
srv_group sg2 {
    server 127.0.0.1:8081;
}
srv_group sg3 {
    server 127.0.0.1:8082;
}

vhost example.com {
    proxy_pass sg1;
    tls_certificate     /root/certbot/example/cert.pem;
    tls_certificate_key /root/certbot/example/privkey.pem;
}
vhost library.com {
    proxy_pass sg2;
    tls_certificate     /root/certbot/library/cert.pem;
    tls_certificate_key /root/certbot/library/privkey.pem;
}
vhost store.com {
    proxy_pass sg3;
    tls_certificate     /root/certbot/store/cert.pem;
    tls_certificate_key /root/certbot/store/privkey.pem;
}

http_chain {
    host == "example.com" -> example.com;
    host == "library.com" -> library.com;
    host == "store.com"   -> store.com;
    -> block;
}
```

**Example 2.** Two vhosts, but only one supports TLS connections.
If a client requests server names `library.com`, TLS connection is established.
If client doesn't send SNI extension, TLS connection is rejected.
```sh
listen 443 proto=https;
listen 80;

srv_group sg1 {
    server 127.0.0.1:8080;
}
srv_group sg2 {
    server 127.0.0.1:8081;
}

vhost example.com {
    proxy_pass sg1;
    # No TLS certificates: this vhost is available only by HTTP connections.
}
vhost library.com {
    proxy_pass sg2;
    # TLS certificates configured, both HTTP and HTTPS connections to this vhost
    # are possible.
    tls_certificate     /root/certbot/library/cert.pem;
    tls_certificate_key /root/certbot/library/privkey.pem;
}

http_chain {
    host == "example.com" -> example.com;
    host == "library.com" -> library.com;
    -> block;
}
```

**Example 3.** Global certificate is used for two vhosts, while the third uses
it's own certificate. If a client requests server names `example.com`,
`crm.example.com` or doesn't specify any (missing SNI extension), TLS connection
is established  using `/root/certbot/cert.pem` certificate.
If a client requests server name `store.com`, TLS connection is established
using `/root/certbot/store/cert.pem` certificate.
```sh
listen 443 proto=https;
listen 80;

srv_group sg1 {
    server 127.0.0.1:8080;
}
srv_group sg2 {
    server 127.0.0.1:8081;
}
srv_group sg3 {
    server 127.0.0.1:8083;
}

vhost crm.example.com {
    proxy_pass sg1;
}
vhost example.com {
    proxy_pass sg2;
}
# vhost with it's own certificate.
vhost store.com {
    proxy_pass sg3;
    tls_certificate /root/certbot/store/cert.pem;
    tls_certificate_key /root/certbot/store/privkey.pem;
}

# Singe TLS certificate for all the domains except 'store.com'
tls_certificate /root/certbot/cert.pem;
tls_certificate_key /root/certbot/privkey.pem;

http_chain {
    host == "crm.example.com" -> crm.example.com;
    host == "example.com"     -> example.com;
    host == "store.com"       -> store.com;
    -> block;
}
```

**Example 4.** Thousands of vhosts, few have their own certificates, but majority
relies on global certificate. Clients with no SNI extension are allowed to
open TLS connection using global certificate.



```sh
# Normal clients: Vhost names - domain names. No TLS certificates are configured
# global certificates will be used.
vhost baloons-for-sale.com {
   ...
}
vhost bnl.com {
   ...
}
vhost pizza-planet.com {
   ...
}
...

# Temporal clients pool for evaluation purposes. Vhost names - some abstract
# strings, not domain names, since domain names are auto generated.
vhost temp-client1 {
   ...
}
vhost temp-client2 {
   ...
}
vhost temp-client3 {
   ...
}
...

# Special clients with own TLS certificates.
vhost alstoybarn.com {
    ...

    tls_certificate /root/certbot/store/cert_rsa.pem;
    tls_certificate_key /root/certbot/store/privkey_rsa.pem;

    tls_certificate /root/certbot/store/cert_ec.pem;
    tls_certificate_key /root/certbot/store/privkey_ec.pem;
}


# We use one master certificate for all vhosts except very specific ones.
# If there is no 'tls_certificate' sertificate in vhost section, master
# certificate is used.
# Some clients - automation scripts (curl) and IoT devices that doesn't set SNI
# in TLS connections, master certificate is used for them.
# Some vhosts - temporal clients, we provide auto generated 3-rd level domain
# names for them. When a new client is added, we just update http_chain rules,
# but never update pool of vhosts in configuration. Thus we use
# `tls_match_any_server_name` directive to use mater key for all the unknown
# server names.

tls_match_any_server_name;
tls_certificate /root/certbot/cert.pem;
tls_certificate_key /root/certbot/privkey.pem;

# Dynamic rules, updated every two days:
http_chain evaluation_clients {
    host == "mrpotato.cdn.com" -> temp-client1;
    host == "linguine.cdn.com" -> temp-client2;
    host == "zurg.cdn.com" -> temp-client3;
    -> block;
}

# Constant rules, almost never updated.
http_chain {
    # Normal clients:
    host == "baloons-for-sale.com" -> baloons-for-sale.com;
    host == "bnl.com" -> bnl.com;
    host == "pizza-planet.com" -> pizza-planet.com;

    # Special clients
    host == "alstoybarn.com" -> alstoybarn.com;

    # Clients on evaluation period
    -> evaluation_clients;
}
```

## Certificate chains

If the server certificate is issued by Authority not known by the clients,
chain of intermediate certificates up to root CA should be sent to clients
in addition to server certificate.

To do so, just append intermediate certificates to file with server certificate.
```sh
cat server.crt intermediate1_cart.crt intermediate1_cart.crt > server_chained.crt
```


# Zero-downtime certificate update with Certbot

[Certbot](https://certbot.eff.org/) provides API to automatically get free
certificates from [Let's Encrypt](https://letsencrypt.org/) service.

We recommend to use [webroot](https://letsencrypt.readthedocs.io/en/latest/using.html#webroot)
plugin with Tempesta FW, for example:
```
# certbot certonly --webroot -w /your/site/root/ --preferred-challenges http -d your.domain.com
```

Configure your Tempesta FW to work with the certificate and private key updated
by certbot:
```
tls_certificate /etc/letsencrypt/live/your.domain.com/cert.pem;
tls_certificate_key /etc/letsencrypt/live/your.domain.com/privkey.pem;
```

To make certbot reload Tempesta FW configuration on certificate update, add
following renewal hook to `/etc/letsencrypt/renewal/your.domain.com.conf`
(supposed that you've installed Tempesta FW from
[packages](https://github.com/tempesta-tech/tempesta/wiki/Install-from-packages)):
```
renew_hook = systemctl reload tempesta-fw.service
```

Finally, check your certbot configuration with
```
sudo certbot renew --dry-run
```
If it shows no errors, then you did everything right.


# Resources

* [Performance study of kernel TLS handshakes (Netdev 0x14)](https://netdevconf.info/0x14/session.html?talk-performance-study-of-kernel-TLS-handshakes)
* [Kernel TLS handshakes for HTTPS DDoS mitigation (Netdev 0x12)](https://www.netdevconf.org/0x12/session.html?kernel-tls-handshakes-for-https-ddos-mitigation)
* [Tempesta TLS performance, Wiki](https://github.com/tempesta-tech/tempesta/wiki/HTTPS-performance)
* [Security/Server Side TLS](https://wiki.mozilla.org/Security/Server_Side_TLS),
  Mozilla Wiki.

