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
E.g. The same vhost name or is configured to handle completely
different HTTP application after reconfiguration. Or HTTP tables has changed
significantly so the same requests will be forwarded to different vhosts. Since
TempestaFW doen't break existent user sessions, clients may receive
unexpected content. Such changes defines application logic, which TempestaFW
is not aware of, so such transition issues can't be spotted and reported.
