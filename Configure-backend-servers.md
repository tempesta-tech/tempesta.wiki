# Maximum Supported Connections

Optimal configuration for an HTTP server hidden behind reverse proxy differs from optimal for one serving clients directly. The server behind TempestaFW doesn't need to serve a lot of connections from a different clients. Instead it serves the exact number of connections created by TempestaFW. This exact number is stated in TempestaFW configuration file by the option `conns_n`, e.g.:
```
server 192.168.0.1:8080 conns_n=64;
```

Most modern HTTP servers allow to configure a number of parallel threads or processes and a maximum number of connections that can be handled by single thread/process. If each thread/process is configured to process much more connections than will be used, single thread/process of backend server may pull all the load and lead to misusing of hardware resources. Thus, limitation of number of connections across all threads/processes should be set twice bigger than `conns_n` parameter in TempestaFW configuration. This will allow TempestaFW to successfully reopen connections, closed by backend server. In this case load of backend server will be fairly distributed across all threads/processes.

E.g.:
TempestaFW configuration:
```
server 192.168.0.1:8080 conns_n=256;
```
Nginx configuration:
```
worker_processes 4;

events {
    worker_connections   128;
    use epoll;
}

...
```

# Connection Live Time

TempestaFW maintain the exact number of connections with each backend server. If server closes connections rather fast overall throughput will remain low since under high load TempestaFW-to-backend connections will be closed and reopened very often. E.g. Nginx by default closes connection after 100 requests. To maximize overall throughput configure backend servers to keep connections alive as long and possible to reduce frequency of reopening  TempestaFW-to-backend connections.

E.g., Ngnix configuration:
```
http {
    keepalive_requests 100000;

    ...
}

...
```