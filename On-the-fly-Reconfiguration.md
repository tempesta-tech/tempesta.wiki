On-the-fly reconfiguration, or live reconfiguration, or in-service configuration
update, can be used to change TempestaFW configuration without stopping,
unnecessary backend server reconnects, client disconnects, HTTP sessions losses.

# Prerequisites

Prior to starting using the on-the-fly configuration, make sure that you have the following environment:
- TempestaFW version **0.5.0-pre8** or later.

# On-the-fly Configuration possibilities

Tempesta FW allows to update 
[load balancing rules](https://github.com/tempesta-tech/tempesta/wiki/Scheduling-and-Load-Balancing)
on the fly. It is allowed to:
- add a new server group;
- add a new server to a server group;
- add more connections to a server;
- remove server from a server group;
- remove entire server group;
- change scheduler attached to a server group;
- modify various [server group options](https://github.com/tempesta-tech/tempesta/wiki/Servers:-Tempesta's-side);
- modify [virtual hosts, locations and related options](https://github.com/tempesta-tech/tempesta/wiki/Virtual-hosts-and-locations);
- modify [HTTPtables](https://github.com/tempesta-tech/tempesta/wiki/HTTP-tables)
  rules to change load distribution across virtual hosts.

The list of available on-the-fly reconfiguration actions may be extended in future versions.


# Request On-the-fly Reconfiguration

Using on-the-fly reconfiguration is simple:
- update configuration file;
- request for on-the-fly reconfiguration using startup script or systemd unit file:
```
$ ${tempesta_src_dir}/scripts/tempesta.sh --reload
systemctl reload tempesta-fw.service
```

After reconfiguration is requested TempestaFW will parse the updated configuration
file and apply it. If the updated configuration is not valid it won't be applied
and TempestaFW will continue to use last valid configuration.

Make sure there is enough free memory space to use the updated configuration.
Otherwise critical errors may happen during applying of
the updated configuration and TempestaFW will be fully stopped since it's effective
configuration will be far away from both original and updated configurations.


# Graceful Server Shutdown

TempestaFW supports graceful server removal. 
If a server removed from the configuration is still alive, then TempestaFW keeps
connections to that server open until there is pending responses from the server.
If the server group is configured to use sticky sessions, the server will be
still in use until all pinned sessions are finished. New sessions or requests
won't be assigned to that server. Since HTTP sessions can be almost infinite, 
the `grace_shutdown_time` 
[configuration option](https://github.com/tempesta-tech/tempesta/wiki/Servers:-Tempesta's-side#grace-shutdown) 
specifies maximum time limit in seconds to wait for sessions to close before
all connections to the server are terminated.

If the grace timeout is not set, then all the connections to the removed
server are terminated immediately on reconfiguration.

# Restart vs On-the-fly Reconfiguration

On-the-fly reconfiguration is not applicable for some cases and the full restart
is required.

Not all configuration options may be changed during on-the-fly reconfiguration.
All configuration directives that can be changed during reconfiguration are
listed in 
[On-the-fly Configuration possibilities section](#on-the-fly-configuration-possibilities).

Sometimes there is no logically correct transition from original to updated
configuration even if both configurations are semantically valid and correct.
E.g. the same servers and server groups are configured to handle completely
different HTTP application after reconfiguration. Users of the pinned HTTP
sessions to that servers will receive not the responses they expected.

Here is an examples of such case. Let's imagine we have original configuration
as below. Then we decide, that server_group `B` is not used most of the time 
and we can use that servers for other HTTP application. So we prepare the 
updated configuration (right column). In this case after reconfiguration clients 
pinned to group `B` will start to receive a wrong content.
```
     Original configuration              |          Updated Configuration
-----------------------------------------|--------------------------------------
srv_group A {                            | srv_group A {
  ...                                    |   ...
  sticky_sessions;                       |   sticky_sessions;
}                                        | }
srv_group B {                            | srv_group B {
  ...                                    |   ...
  sticky_sessions;                       |   sticky_sessions;
}                                        | }
                                         | vhost appA {  
vhost app {	                         | 	proxy_pass A;
  proxy_pass A backup=B;                 | }
}                                        | vhost appB { 
                                         | 	proxy_pass B;
                                         | }
sched_http_rules {                       | sched_http_rules {
  match app hdr_host eq "a.com";         |   match appA hdr_host eq "a.com";
}                                        |   match appB hdr_host eq "b.com";
                                         | }
sticky enforce;                          | sticky enforce;
```

In the same time there might be situations when it looks like that the same
server group is responsible for different HTTP services in original and updated
configuration. But actually that's not true. E.g. the application is the same
but it's DNS address changed, see example below.
```
     Original configuration              |          Updated Configuration
-----------------------------------------|--------------------------------------
srv_group A {                            | srv_group A {
  ...                                    |   ...
  sticky_sessions;                       |   sticky_sessions;
}                                        | }
vhost appA {	                         | vhost appA {  
  proxy_pass A;                          | 	proxy_pass A;
}                                        | }
sched_http_rules {                       | sched_http_rules {
  match appA hdr_host eq "app.a.com";    |   match appA hdr_host eq "apps.a.com";
}                                        | }
sticky enforce;                          | sticky enforce;
```

TempestaFW can't figure out if the transition from original configuration to
updated one is valid or not. System administrator is responsible to provide
valid configuration file for on-the-fly reconfiguration.
