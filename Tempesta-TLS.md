# Compatibility

Tempesta TLS was forked from GPL version of
[mbed TLS 2.8.0](https://tls.mbed.org/download/start/mbedtls-2.8.0-gpl.tgz).
The main changes are:
* Zero-copy I/O;
* Awareness about current TCP congestion and receive windows;
* Using Linux native crypto API with optimized algorithm implementations.

Tempesta TLS supports TLS 1.2 only and TLS 1.3 is
[going](https://github.com/tempesta-tech/tempesta/issues/1031) to be implemented
soon. Any SSL versions as well as old TLS versions such as 1.0 and 1.1 aren't
supported. Insecure features commented in
[RFC 2525](https://tools.ietf.org/html/rfc7525) are also gone: compression,
renegotiations, RC4, MD5, DES, truncated HMAC and so on.


# Configure TLS/SSL

TempestaFW allows the use of TLS-encrypted HTTP connections (HTTPS).
HTTPS traffic is terminated on TempestaFW. Backend servers always receive
unencrypted traffic.

It is required that public certificate and private key are configured as
follows:
```
tls_certificate /path/to/tfw-root.crt;
tls_certificate_key /path/to/tfw-root.key;
```

[PKCS#12](https://en.wikipedia.org/wiki/PKCS_12) format is'n supported, please
use OpenSSL command line tool to convert file formats if you want to store
certificates in PKCS#12. Also, `proto=https` option is needed for the `listen`
[directive](https://github.com/tempesta-tech/tempesta/wiki/Handling-clients#listening-address).


# Self-signed certificate generation

In case of using a self-signed certificate with Tempesta, it's
convenient to use OpenSSL to generate a key and a certificate. The
following shell command can be used:

```
openssl req -new -days 365 -nodes -x509 -newkey ec \
	-pkeyopt ec_paramgen_curve:prime256v1 \
	-keyout tfw-root.key -out tfw-root.crt
```

You'll be prompted to fill out several X.509 certificate fields. The
values are the same for the subject and the issuer in a self-signed
certificate. Use any valid values as you like.

The file `tfw-root.key` contains the private key, and the file
`tfw-root.crt` contains the public X.509 certificate. Both are in PEM
format. These files are used in TempestaFW configuration as follows:
```
tls_certificate /path/to/tfw-root.crt;
tls_certificate_key /path/to/tfw-root.key;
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
If it shouws no errors, then you did everything right.


# Resources

* [Tempesta TLS: design and performance](https://www.netdevconf.org/0x12/session.html?kernel-tls-handshakes-for-https-ddos-mitigation)
* [Security/Server Side TLS](https://wiki.mozilla.org/Security/Server_Side_TLS),
  Mozilla Wiki.

