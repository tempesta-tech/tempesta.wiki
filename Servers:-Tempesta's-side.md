TempestaFW maintains user defined number of connections to the each backend
server. Each connection can be in one of the next states: _active_, 
_failovering_ or _dead_.

After server connection is established it  became _active_ and _schedulable_:
new incoming request can be assigned to the connection by placing into the it's
_forward queue_ and will be forwarded as soon as possible. If the connection
is terminated for any reason several attempts is made to restore connection.
During restoring (_failovering_) server connection is not schedulable, 
i.e. it doesn't accept new requests. Once connection is restored it becomes
schedulable again and proceeds with forwarding requests from _forward queue_.

If a connection can't be restored within given number of tries it is considered
as _dead_. All requests from it's _forward queue_ will be rescheduled to
other server connections if possible. TempestaFW will continue trying to
restore the connection, but it will remain not schedulable until the connection
would be finally established.

Unlike Nginx, HAProxy and Varnish, TempestaFW supports and use by defaults
[pipelining of HTTP messages](https://tools.ietf.org/html/rfc7230#section-6.3.2).
Option `server_queue_size` controls size of pipelined messages queue
(_forward queue_).

Directive to add a single server:
```
server <IPADDR>[:<PORT>] [conns_n=<N>] [weight=<N>];
```

***

`IPADDR`: Either IPv4 or IPv6 address of the server. IPv6 address must be
enclosed in square brackets. Hostnames are not allowed.  
Defaults: -  
Example:
```
server 192.168.1.1;
server [fc00::1];
```

***

`PORT`: Port used on backend server, optional parameter.  
Defaults: `80`  
Example:
```
server 192.168.1.1:8080;
server 192.168.1.1:12345;
```

***

`conns_n=<N>`: The number of parallel connections to the server in range \[1, 65535\].  
Defaults: `32`  
Example:
```
server 192.168.1.1 conns_n=344;
```

***

`weight=<N>`: The static weight of the server in range \[1, 100\].  
Defaults: `50`  
The option is used only with the static ratio scheduler. See 
[schedulers page](https://github.com/tempesta-tech/tempesta/wiki/Scheduling-and-Load-Balancing#ratio-scheduler)
for more info.  
Example:
```
server 192.168.1.1 weight=42;
server 192.168.1.2 weight=93;
```


# Server Groups

_Interchangeable_ backend servers can be grouped together into a single 
control unit called _server group_. Load distribution between
servers within the group is controlled by _scheduler_ attached to the group.
To see how different scheduling models affects load distribution refer to
[schedulers page](https://github.com/tempesta-tech/tempesta/wiki/Scheduling-and-Load-Balancing).

Each server group can contain up to 65535 servers and the total amount of
server groups is unlimited.


```
srv_group <NAME> {
	server <IPADDR>[:<PORT>] [options];
	server <IPADDR>[:<PORT>] [options];
	server <IPADDR>[:<PORT>] [options];
	...
	<OPTIONS>
}
```

`NAME`: Unique identifier of the group to reference it later in configuration
file. Servers that are defined outside of any group implicitly form a special group
called `default`.  
Defaults: -  
Example:
```
# Group called "static_storage":
srv_group static_storage {
	server 10.10.0.1:8080;
	server 10.10.0.2:8080;
	server [fc00::3]:8081;
}

# Implicit "default" group:
server 192.168.1.1;
server [fc00::1]:80 conns_n=1000;
```

`<OPTIONS>`: Options applied to entire server group, described in 
[next Section](#server-group-options).

You can use the `default` server group name, e.g.
```
listen 80;
cache 0;

server 127.0.0.1:8000;

vhost default_vhost {
	proxy_pass default; # reference to the server group
}
http_chain {
	-> default_vhost;
}
```


# Server Group Options

A number of options allow to tune load distribution within servers in group,
performance and to swich off/on some features on per group basis. Options defined 
outside of any server group can be used to override default options for the following
server groups.

***

`server_connect_retries <N>`: The maximum number of re-connect attempts after
which the server connection is considered _dead_. The value of zero 
means unlimited number of attempts.  
Defaults: `10`  
Example:
```
srv_group static_storage {
	server 10.10.0.1:8080;
	
	server_connect_retries 5;
}
```

***

If a server connection fails intermittently, then requests may sit in the
connection's forwarding queue for some time. The next two directives set
certain allowed limits before these requests are considered failed.
When one or both of these limits is exceeded for a request, the request is
evicted and an error is returned to a client.

`server_forward_retries <N>`: Number of attempts to re-forward
the same request to a server. The value of zero means that requests will be 
sent only once.  
Defaults: `5`  
Example:
```
srv_group static_storage {
	server 10.10.0.1:8080;
	
	server_forward_retries 0;
}
```


`server_forward_timeout`: Maximum time frame in seconds within which
a request may still be forwarded. The value of zero means unlimited timeout.  
Defaults: `60`  
Example:
```
srv_group static_storage {
	server 10.10.0.1:8080;
	
	server_forward_timeout 10;
}
```

***

`server_retry_nonidempotent`: If stated allow re-forwarding and re-scheduling of
non-idempotent requests in a failed server connection.  
Defaults: re-forwarding and re-scheduling of non-idempotent requests is not allowed.  
Example:
```
srv_group static_storage {
	server 10.10.0.1:8080;
	
	server_retry_nonidempotent;
}
```

***

`server_queue_size <N>`: Size of _forward queue_ for each server connection in
range \[0, 2147483647\].  
`0` - maximum alowed size of queue;  
`1` - pipelining is disabled.  
Defaults: `1000`  
Example:
```
srv_group static_storage {
	server 10.10.0.1:8080;
	
	server_queue_size 2000;
}
```

***

`sched <SCHED_NAME> [OPTIONS]`: Scheduler used to distribute load within servers
in group. `SCHED_NAME` - type of scheduler, `OPTIONS` - scheduler-specific options.
For more information refer to 
[schedulers page](https://github.com/tempesta-tech/tempesta/wiki/Scheduling-and-Load-Balancing).  
Defaults: `ratio` scheduler with default options.  
Example:
```
srv_group static_storage {
	server 10.10.0.1:8080;
	
	sched ratio dynamic;
}
```

***

`sticky_sessions [allow_failover]`: If stated use TempestaFW sticky cookie to pin HTTP
sessions to servers and bypass full scheduling algorithm. `allow_failover` option
can be used to allow re-pinning sessions to a new server in group if previous went offline.
Sticky cookies must be enabled to use the feature.
For more information refer to 
[schedulers page](https://github.com/tempesta-tech/tempesta/wiki/Scheduling-and-Load-Balancing).  
Defaults: sessions pinning is disabled.  
Example:
```
srv_group static_storage {
	server 10.10.0.1:8080;
	
	sticky_sessions;
	# or
	sticky_sessions allow_failover;
}
```

***

`health <ID>`: Health monitor with name `ID` to track HTTP availability of servers in server group.
For more information refer to 
[health monitor page](https://github.com/tempesta-tech/tempesta/wiki/Health-monitor).  
Defaults: health monitor is disabled for server group.  
Example:
```
srv_group main {
	server 10.10.0.1:8080;
	server 10.10.0.2:8080;

	health h_monitor1;
}
``` 

# Grace shutdown

When the on-the-fly reconfiguration is requested a removed backend server remain 
used by TempestaFW until there is active sessions pinned to the server. See
[on-the-fly reconfiguration](https://github.com/tempesta-tech/tempesta/wiki/On-the-fly-reconfiguration) for more details.

`grace_shutdown_time <LIMIT>`: maximum time limit in seconds to wait before
all connections to the removed server are terminated. 
