# Configure TLS/SSL

TempestaFW allows the use of TLS-encrypted HTTP connections (HTTPS).
HTTPS traffic is terminated on TempestaFW. Backend servers always receive
unencrypted traffic.

It is required that public certificate and private key are configured as
follows:
```
ssl_certificate /path/to/tfw-root.crt;
ssl_certificate_key /path/to/tfw-root.key;
```

Also, `proto=https` option is needed for the `listen` 
[directive](https://github.com/tempesta-tech/tempesta/wiki/Handling-clients#listening-address).

# Self-signed certificate generation

In case of using a self-signed certificate with Tempesta, it's
convenient to use OpenSSL to generate a key and a certificate. The
following shell command can be used:

```
openssl req -nodes -new -x509 -keyout tfw-root.key -out tfw-root.crt
```

You'll be prompted to fill out several X.509 certificate fields. The
values are the same for the subject and the issuer in a self-signed
certificate. Use any valid values as you like.

The file `tfw-root.key` contains the private key, and the file
`tfw-root.crt` contains the public X.509 certificate. Both are in PEM
format. These files are used in TempestaFW configuration as follows:
```
ssl_certificate /path/to/tfw-root.crt;
ssl_certificate_key /path/to/tfw-root.key;
```