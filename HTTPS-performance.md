The following document describes HTTPS performance analysis and benchmark.


# Hardware

We used 3 servers, all of them connected together with 10Gbps links:

1. Device Under Test: Intex Xeon E3-1240v5 (4 cores, 8 ht), Mellanox MT26448 (10Gbps), 32GB RAM;

2. Load generator 1: Intel Xeon E5-1650v3 (6 cores, 12 ht), Mellanox MT26448 (10Gbps), 64GB RAM;

3. Load generator 2: Intel Xeon E5-2670 (8 cores, 16 ht), Mellanox MT26448 (10Gbps), 32GB RAM;

Both load generators are used for the same roles and can be replaced with a
single server if it's powerful enough to load the DUT.


# Software


## DUT

* Debian 9 Stretch

The web-server is one of the following:
* Linux kernel 4.16 (from official debian-backports repository)
* Nginx Mainline (from [official Nginx repository](https://nginx.ru/en/linux_packages.html)
for Debian 9) which is proven to be fastest userspace web-server
* OpenSSL 1.1.0f

or

* Tempesta's patched Linux kernel 4.14
* Tempesta FW



## Load Generators

* Debian 9 Stretch
* Linux kernel 4.16 (from official debian-backports repository)
* Slightly patched [thc-ssl-dos](https://github.com/vanhauser-thc/THC-Archive/blob/master/Exploits/thc-ssl-dos-1.4.tar.gz) utility for performing TLS DoS attacks.
Single-line patch is used to make single TLS handshake in single TCP connection;
another five-line patch allows to define used cipher. from command line.
* [Yandex Tank](https://github.com/yandex/yandex-tank)
* [Wrk](https://github.com/wg/wrk)


## Linux Configuration

Linux is configured in the same way for all the servers.

```
echo never > /sys/kernel/mm/transparent_hugepage/enabled
sysctl -w fs.file-max=5000000
sysctl -w net.core.netdev_max_backlog=1000000
sysctl -w net.core.rmem_default=10000000
sysctl -w net.core.rmem_max=10000000
sysctl -w net.core.somaxconn=131072
sysctl -w net.core.wmem_default=100000000
sysctl -w net.core.wmem_max=100000000
sysctl -w net.ipv4.conf.all.rp_filter=0
sysctl -w net.ipv4.conf.default.rp_filter=0
sysctl -w net.ipv4.ip_local_port_range='1024 65535'
sysctl -w net.ipv4.tcp_congestion_control=highspeed
sysctl -w net.ipv4.tcp_ecn=0
sysctl -w net.ipv4.tcp_fastopen=1
sysctl -w net.ipv4.tcp_fin_timeout=10
sysctl -w net.ipv4.tcp_low_latency=1
sysctl -w net.ipv4.tcp_max_syn_backlog=131072
sysctl -w net.ipv4.tcp_max_tw_buckets=2000000
sysctl -w net.ipv4.tcp_mem='80000000 80000000 80000000'
sysctl -w net.ipv4.tcp_rmem='80000000 80000000 80000000'
sysctl -w net.ipv4.tcp_sack=0
sysctl -w net.ipv4.tcp_timestamps=0
sysctl -w net.ipv4.tcp_tw_reuse=1
sysctl -w net.ipv4.tcp_window_scaling=1
sysctl -w net.ipv4.tcp_wmem='80000000 80000000 80000000'
sysctl -w vm.percpu_pagelist_fraction=8
```

## Load generation scripts

Unfortunately `thc-ssl-dos` doesn't support multithreading thus a simple script
is used to spawn one process per CPU core:

```
#!/bin/bash

procs=`nproc`
for i in `seq 1 ${procs}`;
	do
		../thc-tls-dos/src/thc-ssl-dos -l 200 		\
			-c "ECDHE-%KEY%-AES256-GCM-SHA384"	\
			--accept %DUT_IP% %DUT_PORT_TEST% > dos_log_${i} &
	done
```

`-l 200` option sets 200 concurrent connections between threads. Not a big
number, but it's sufficient, since the tool immediately closes TCP connection
after TLS handshake was performed.

`-c "ECDHE-%KEY%-AES256-GCM-SHA384"` sets cipher used to establish TLS connection.
`%KEY%` parameter is replaced by two possible values: `RSA` and `ECDSA`.

`%DUT_IP%` and `%DUT_PORT_TEST%` parameters are replaced with the DUT IP address
and web-server port respectively.

`thc-tls-tool` prints statistics to standard output stream every second, to
collect the stats across all processes a simple script is used:

```
#/bin/bash

procs=`nproc`
rm dos_log_all
for i in `seq 1 ${procs}`;
do
	tail -n 2 dos_log_${i} | head -n 1 >> dos_log_all
done

res=`perl -ne '/\[(\d+)/ && print "$1 + ";' dos_log_all`
echo "Total handshakes per second: `perl -e "print $res 0;"`"
```

The next configuration is used to generate load by Yandex tank:
```
phantom:
  address: %DUT_IP%:%DUT_PORT_TEST%
  ssl: true
  headers:
    - "[Connection: close]"
  uris:
    - /%URI%
  load_profile:
    load_type: rps
    schedule: const(6000, 10m)
console:
  enabled: true
telegraf:
  enabled: false
```
`%DUT_IP%` and `%DUT_PORT_TEST%` parameters are replaced with the DUT IP address
and web-server port respectively.
%URI% - requested uri. The `Connection: close` header is added to close the
connection right after the response is sent.

Alternatively, `wrk` can be used:
```
wrk -c 1000 -t `nproc` -d 10m -H "Connection: close" https://%DUT_IP%:`%DUT_PORT_TEST%`/%URI
```
The main difference between wrk and Yandex Tank is constant load feature.
While the wrk tries to load the web server as fast as possible, Yandex Tank
generates constant load which can give more predictable results.

Nginx configuration as follows:
```
pid /tmp/nginx_tls_test.pid ;

worker_processes auto;

events {
    multi_accept on;
    worker_connections 65535;
    use epoll;
}
worker_rlimit_nofile 65535;

http {
    keepalive_timeout 65;
    keepalive_requests 100000;

    sendfile         on;
    tcp_nopush       on;
    tcp_nodelay      on;

    open_file_cache max=1000;
    open_file_cache_valid 30s;
    open_file_cache_min_uses 2;
    open_file_cache_errors off;

    # [ debug | info | notice | warn | error | crit | alert | emerg ]
    # Fully disable log messages.
    error_log /dev/null emerg;

    # Disable access log altogether.
    access_log off;

    server {
        listen %DUT_PORT_N%;
        listen %DUT_PORT_N_SSL% ssl;

        location / {
            root /var/www/html/ ;
        }
    }

    # SSL configuration.

    ssl_certificate /tmp/tfw-root.crt;
    ssl_certificate_key /tmp/tfw-root.key;

    ssl_session_timeout 5m;

    # Disable old protocols.
    ssl_protocols TLSv1.2;
    # Use only modern ciphers.
    ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-SHA384:ECDHE-RSA-AES256-SHA384:ECDHE-ECDSA-AES128-SHA256:ECDHE-RSA-AES128-SHA256';
    ssl_prefer_server_ciphers on;

    # Not used: OSCP stampling. Affects handshake time, but benchmarkers
    # doesn't validate certificate anyway.

    # Not used: ssl_session_cache, ssl_session_tickets. New TCP connection
    # - new handshake.
    # Simulate tonns of unique clients to stress test the handshakes.
    ssl_session_cache off;
    ssl_session_tickets off;
}
```

Tempesta FW configuration:
```
server 127.0.0.1:%DUT_PORT_N%;
vhost default {
    proxy_pass default;
}

cache 2;
cache_fulfill * *;

listen %DUT_PORT_T%;
listen  %DUT_PORT_T_SSL% proto=https;


tls_certificate /tmp/tfw-root.crt;
tls_certificate_key /tmp/tfw-root.key;
```

Resources on the servers:
* `/0` - File withe single `0` symbol. The shortest response body possible for
the GET request
* `/` - 20Kb text file, ordinary html page.

## TLS Certificates

The same certificates and keys are used for both Tempesta and Nginx. Since
clients doesn't check the authority of the certificate, self-signed certificates
are used.

The certificates can be generated in the following way:
```
#!/bin/bash

SUBJ="/C=US/ST=Washington/L=Seattle/O=Tempesta Technologies Inc./OU=Testing/CN=tempesta-tech.com/emailAddress=info@tempesta-tech.com"
KEY_NAME="tfw-root.key"
CERT_NAME="tfw-root.crt"

echo Generating RSA key...

mkdir -p RSA
cd RSA
openssl req -new -days 365 -nodes -x509					\
	-newkey rsa:2048						\
	-subj "${SUBJ}" -keyout ${KEY_NAME} -out ${CERT_NAME}
cd ..

echo Generating ECDSA key...

mkdir -p ECDSA
cd ECDSA
openssl req -new -days 365 -nodes -x509					\
	-newkey ec -pkeyopt ec_paramgen_curve:prime256v1		\
	-subj "${SUBJ}" -keyout ${KEY_NAME} -out ${CERT_NAME}
cd ..

echo Done.
```



# Tests description

The TLS performance is the only subject for the current research, so both
servers are configured to server requests from cache. The cache is populated
by preliminary `curl` requests. Target scenario: single TCP connection ->
new HTTPS session from a new client, full handshake is performed, no session
resumption is allowed. Thus options normally used to optimize
TLS handshake performance with the known clients: SSL sessions cache,
SSL tickets and OSCP stapling - are disabled.


In all tests `perf` report is analized to find possible performance bottle necks.


## TLS Handshakes DoS

Load generator: `thc-ssl-dos`. A client opens connection to the server,
performs a TLS handshake and closes the connection. No data is sent over the
TLS connection.

Expected behaviour: DUT is overloaded with expensive TLS handshake operations,
Number of established TLS connections (handshakes) per second is relatively
small. The same server with the same configuration can handle much more
requests on active (established) connections.

Test aims: analyse performance issues during handshake handling; find out
estimated DoS throughput to overload the server.

## Continuous TLS load

Load generator: wrk or Yandex Tank.

Expected behaviour: server with in-place (de-)encryption has better throughput.

Test aims: analyse performance issues during serving persistent connections with
multiple requests in a single connection; determine performance in
response-per-second metrics.

