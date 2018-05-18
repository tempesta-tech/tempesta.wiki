TempestaFW can work with thousands backend servers. Some of them are
interchangeable and proper load balancing is needed. Others provide completely
different services, so it is important to chose the right server according
to a client request. TempestaFW supports a set of _schedulers_ to complete
all this requirements.

In TempestaFW configuration file all backend servers must be grouped by
single service principle: each server group must contain sorely interchangeable
servers. See chapter 
[Servers: Tempesta's side](https://github.com/tempesta-tech/tempesta/wiki/Servers:-Tempesta's-side)
for more information on syntax. Server groups in turn are linked with particular virtual hosts and
locations (see [Virtual hosts and locations](https://github.com/tempesta-tech/tempesta/wiki/Virtual-hosts-and-locations) and [Proxy pass](https://github.com/tempesta-tech/tempesta/wiki/Virtual-hosts-and-locations#proxy-pass)). 

```
Fig. 1: General Scheduling routine

                      HTTP Request
                           ↓
              ┌────────────┴────────────┐
    ┌─────────┴─────────┐     ┌─────────┴─────────┐
    │ Vhost Schedulers: │     │ Sticky Session    │
    │ HTTP tables       │     │ Scheduler         │
    └─────────┬─────────┘     └─────────┬─────────┘
              │                         │
    ┌─────────┴─────────┐               │
    │ Load Balancing    │               │
    │ Schedulers:       │               │
    │ Ratio, Hash       │               │
    └─────────┬─────────┘               │
              └────────────┬────────────┘
                           ↓
               Backend Server Connection
```

To forward HTTP request TempestaFW choses an active backend server
connection. First request pass though _Vhost schedulers_ which analyses HTTP
request to find out the target virtual host and location and then request pass
to corresponding server group. Currently only one virtual host scheduler is
available: _HTTP tables_. Then _Load Balancing Scheduler_ attached
to the chosen server group picks the most suitable connection to back end server.
_Ratio_ and _Hash_ schedulers are available for that role.

If target backend server connection is found, it will be used to forward the
request to backend server. If no target server group can be used or no live
connection available in target server group, error 502 will be forwarded to
HTTP client as a response.

Sticky Sessions scheduler pins HTTP sessions to specific servers and bypasses
generic scheduling routine. 


# HTTP tables

As mentioned above, HTTP tables is a virtual host scheduler, it looks inside
of an HTTP request and examines it's contents such as URI and headers to find
out the target virtual host. The work of HTTP tables is represented by a list
of linked HTTP chains. Each chain contains pattern-matching rules that map
certain header field values to virtual host.

The full syntax is as follows:
```
http_chain NAME {
	[ FIELD == (!=) ARG ] -> ACTION [ = VAL];
	...
}
```
`NAME`: Unique identifier of HTTP chain

`FIELD` is an HTTP request field such as uri, host, etc.
Supported `FIELD` keywords:
  * `uri` - only a part of URI is looked at that contains the path and the query string if any (e.g. "/abs/path.html?query&key=val#fragment").
  * `host` - the host part from URI in HTTP request line, or the value of "Host" header field. The Host part in URI takes priority over the Host header field value.
  * `hdr_host` - the value of the "Host" header field.
  * `hdr_conn` - the value of the "Connection" header field.
  * `hdr_ref` - the value of the "Referer" header field.
  * `hdr_raw` - the contents of any other HTTP header field as specified by `ARG`, which must include contents of an HTTP header starting with the header field name. Processing of `hdr_raw` may be slow as it requires walking over all headers of an HTTP request.
  * `mark` - the value of netfilter mark of request's skb.

`ARG` is an argument (such as "/foo/bar.html", "example.com", etc.) for comparison
with `FIELD`. The type of comparison for `FIELD` and `ARG` depends on `==` (`!=`) sign
and on wildcard existance in `ARG`:
  * `==`: "ARG" => `eq` / "ARG\*" => `eq_prefix` / "*ARG" => `eq_suffix`.
  * `!=`: "ARG" => `non_eq` / "ARG\*" => `non_eq_prefix` / "*ARG" => `non_eq_suffix`.

Types of comparison operations:
  * `eq` - `FIELD` is fully equal to the string specified in `ARG`.
  * `non_eq` - `FIELD` is not equal to the string specified in `ARG`.
  * `eq_prefix` - `FIELD` starts with the string specified in `ARG`.
  * `non_eq_prefix` - `FIELD` doesn't starts with the string specified in `ARG`.
  * `eq_suffix` - `FIELD` ends with the string specified in `ARG`.
  * `non_eq_suffix` - `FIELD` doesn't ends with the string specified in `ARG`.

`ACTION` is a rule action with appropriate type; possible types are:
  * `vhost` reference - rule with such action pass the request to specified virtual host (must be defined earlier in configuration file).
  * `chain` reference - rule redirects request to other HTTP chain (must be defined earlier and must not be the same as current).
  * `mark` - rule set `netfilter` marks into all skbs for all matched requests.
  * `block` - rule blocks all matched requests.

`VAL` is possible value for specified action; only `mark` action is allowed to
have value (unsigned integer type).

> Note: all `http_chain` directives must be defined after definition of all
virtual hosts; configuration order `srv_groups/servers -> vhosts -> http_chains`
is mandatory. 

Rule entry is a single instruction for HTTP table that says: take the `FIELD`
of http request, compare it with `ARG`. If they match, then apply rule `ACTION`
(with possible `VAL`) to that request.
For every HTTP request, HTTP table executes all rule instructions in all
linked HTTP chains (beginning from the main chain) sequentially until it finds
a match. If no match is found, then the request is dropped.

Default match rule can be specified. Its syntax looks like this:
```
	-> ACTION;
```
This rule works as last resort option, and if specified it applies designated
action to requests that didn't match any more specific rule. As all match
rules are processed in sequential order, this rule must come last to serve
the intended role.
One main HTTP chain (without name) must be specified after all other chains in
configuration file. If no main chain is specified, it is created implicitly.
In this case one default match rule pointing to default virtual host will be
created in implicit main chain if default virtual host is present in
configuration and if such default rule (with default virtual host) have not
been specified explicitly in any chain in configuration.
User can explicitly create main HTTP chain with empty list of rules, which
means the complete absence of rules - all incoming requests will be dropped
in such configuration.

Below are examples of HTTP table configuration:
```
srv_group static { ... }
srv_group nts_app { ... }
srv_group foo_app { ... }
srv_group bar_app { ... }
srv_group default { ... }

vhost base {
	proxy_pass static;
	...
}
vhost app {
	proxy_pass default;
	location prefix "?" {
		proxy_pass foo_app;
		...
	}
	location prefix "/static/" {
		proxy_pass static;
		...
	}
	...
}
vhost heavy {
	proxy_pass bar_app backup=foo_app;
	...
}
vhost nts {
	proxy_pass nts_app backup=bar_app;
	...
}

http_chain {
	-> mark = 7;
	-> heavy;
}
http_chain stat {
	-> mark = 6;
	-> base;
}
http_chain natsys {
	host == "static.*"	-> stat;
	host == "*.example.com" -> example;
				-> mark = 5;
				-> nts;
}
http_chain {
	mark     == 1                     -> app;
	mark     == 2                     -> block;
	hdr_conn == "keep-alive"          -> heavy;
	hdr_host == "bar.*"               -> heavy;
	hdr_host == "*natsys-lab.com"     -> natsys;
	hdr_host == "bar.natsys-lab.com"  -> mark = 3;
	hdr_raw  == "X-Custom-Bar-Hdr: *" -> mark = 4;
	uri      == "*.php"               -> app;
	host     == "static.*"            -> app;
	host     == "*tempesta-tech.com"  -> base;
	host     == "foo.example.com"     -> base;
					  -> app;
}
```

**Reaction to server unavailability.** This scheduler doesn't work with servers,
so the reaction depends only on load balancing schedulers attached to the groups.


# Load Balancing Schedulers

Load balancing scheduler controls load distribution within servers in group.
`sched` directive is applied in server group context.  
Defaults: `ratio` scheduler with default options.  
```
sched <SCHED_NAME> [OPTIONS];
```

`SCHED_NAME`: The name of a scheduler available in Tempesta.  
`OPTIONS`: Optional parameters. Not all schedulers have additional options.

Only one `sched` directive is allowed per explicit or implicit group.
Example:
```
# Named server group:
srv_group static_storage {
	server 10.10.0.1:8080;

	sched ratio dynamic;
}

# Implicit "default" group:
server 192.168.1.1;
sched ratio dynamic;
```


## Ratio scheduler

Ratio scheduler balances the load across servers in a group based on each
server's weight. Requests are forwarded more to servers with more weight,
and less to servers with less weight. All connections of the same server are
loaded equally. Weights can be defined statically
by user or counted dynamically according to performance of servers.
As a result, each server in a group receives an optimal load.

**ratio** scheduler may have the following options:
* **static**: The weight of each server in a group is defined statically
with `[weight=<NN>]` option of the `server` directive. This is the default
`ratio` scheduler option.
* **dynamic**: The weight of each server in a group is defined dynamically.
Specific type of dynamic weight is specified with additional options:
    * **minimum**: The current minimum response time from a server;
    * **maximum**: The current maximum response time from a server;
    * **average**: The current average response time from a server;
    * **percentile `[<NN>]`**: The current response time from a server that
    is within specified percentile. The percentile may be one of 50, 75, 90,
    95, 99. If none is given, then the default percentile of 90 is used.
If a specific type of dynamic weight is not specified, then the default type
of `average` is used.
* **predict**: The weight of each server in a group is predicted dynamically
for a time in the future, based on server's behavior in the past. Additional
options include those that are defined for **dynamic** weight, as well as
the following options:
    * **past**: Period of time (in seconds) to keep past response time
    values from a server. The default value is 30 seconds.
    * **rate**: Rate (times per second) of retrieval of past response time
    values. The default value is 20 times per second.
    * **ahead**: Period of time (in seconds) for which to make a prediction;
    It can't be more than half of **past**. The default value is 15 seconds.

> Note, if a Dynamic Scheduler is specified for a group, and there's
> a server in that group with the `weight` option, then an error is produced
> as that combination is incompatible. Same is true for Predictive Scheduler.

The following are examples of scheduler specification in configuration.
Again, only one `sched` directive is allowed per group.
```
# Use ratio scheduler. By default, static weight distribution is used.
srv_group static {
	server 192.168.1.1;		# Server with default weight (50)
	server 192.168.1.1 weight=75;	# Server with explicit weight 75

	sched ratio; # Identical to 'sched ratio static;'
}

# Use dynamic scheduler. By default, current average response time is used
# for weight distribution.
sched dynamic;

# Use dynamic scheduler with maximum response time for weight distribution.
sched dynamic maximum;

# Use dynamic scheduler, default percentile of 90 is used.
sched dynamic percentile;

# Use dynamic scheduler, percentile of 75 is used for weight distribution.
sched dynamic percentile 75;

# Use predictive scheduler, percentile of 75 is used for weight distribution.
# The values of weights of each server are collected for past 60 seconds
# at the rate of 20 times per second, the weight of each server in predicted
# for the time of 2 seconds ahead.
sched predict percentile 75 past=60 rate=20 ahead=2;
```

All server connections are placed in round-robin buffer according to server's
weight. A new request is scheduled to the next connection from the buffer. 
Server connection can be live or dead, so a few attempts are done to pick a
live connection from the round-robin. A lot of attempts doesn't guarantee that
picked connection is alive, so a strict limit is used to make processing of each
request faster and to improve total throughput.

Servers groups should be created with proper care. Server groups should
be created with servers that handle similar resources. For instance, if
servers with static content that is served quickly are grouped together
with servers with dynamic content that is I/O bound, then the quick
response times from servers with static content will be nearly invisible
in comparison to longer response times from servers with dynamic content.
So it is impossible to find out which servers and connections perform better
and the distribution of load with _ratio dynamic_ or _predict_ will
be severely skewed.

**Reaction to server unavailability.** When the static scheduler is used and
a lot of server connections are in failovering or dead state, probability to
pick not live connection from round-robin buffer is higher. Since only a few
scheduling attempts are done, the whole scheduling routine can be failed.
That means that static ratio scheduler should be used only reliable backend
servers which keeps connections alive as long as possible.

Dynamic and Predict schedulers are more fault tolerant. Servers with better
performance get higher weights and are more likely to be chosen during
scheduling routine. So even if the majority of servers in a group are
not available, alive servers take precedence over not available
ones.

**Scheduling non-idempotent requests.** The presence
of a _non-idempotent request_ in a connection means that subsequent requests
may not be sent out until a response is received to the non-idempotent
request. With that in mind, an attempt is made to put new requests to
connections that don't currently have non-idempotent requests. If all
connections have a non-idempotent request in them, then such a connection
is used as there's no other choice.


## Hash scheduler

Hash scheduler distributes load in completely different way. Requests for the
same resources are pinned to the same servers in group by the Rendezvous hashing
(Highest Random Weight) principle. The pinning is persistent: failure of one
server doesn't cause re-pinning of all resources, only resources of the
failed server will be temporaly re-pinned to other servers. When the server will
return back online temporal pinning will be removed and the server will proceed
serving the same resources.

With this scheduling method each backend server handles relatively small set of
resources instead of handling the full web service. Handy if simultaneous access
of different backend servers to the same resources requires synchronization or
if pinning resources to servers can save unnecessary I/O operations.
But the scheduler doesn't track number of requests forwarded to each server.

**Hash** scheduler don't have any additional options:
```
sched hash;
```
Example:
```
srv_group static_storage {
	server 10.10.0.1:8080;

	sched hash;
}
```

Unique hash id is calculated and stored for each server connection. When a new 
request is passed to the scheduler `Uri` field and `Host` header is used to 
calculate hash key for the request. The connection with maximum value of
`(connection hash) XOR (request hash)` is chosen as the most appropriate 
connection for the response. The Hash scheduler provides optimal load for
all servers in a group if number of uri's in web service is many times bigger
than a total number of connections across all servers in the group.

The drawbacks of HRW hashing are:
* The hashing may bring unfairness to the load balancing.  
There may be a case when a server pulls all load from all other servers.
Although it is quite improbable, such condition is quite stable:
it can be fixed only by restarting Tempesta FW.
* If requests for some resources of the Web service are much more frequent
than any others, then corresponding servers may be overloaded.
* The scheduler is slower on large groups than the `ratio` scheduler.

**Reaction to server unavailability.** If a server connection goes down
it is skipped during scheduling. When it is back online, it continues to 
serve  so other connections or servers 

**Scheduling non-idempotent requests.** The scheduler has no special
processing of  _non-idempotent requests_ unlike _ratio_ scheduler.



# Sticky Sessions Scheduler

Another way to distribute load among servers - pin client sessions to
specific servers. The method is also known as persistent sessions. User session
will be processed on the same session from the very beginning to session 
closing. Backend application may rely on this fact and now special 
synchronization between backend nodes is needed.

To distinguish client sessions TempestaFW installs session **Sticky Cookies**
on clients. **Sticky Cookies** must be configured properly to use the feature.
Sticky Sessions Scheduler cannot be used if client doesn't support cookies.

`sticky_sessions [allow_failover]`: Enable Sticky Sessions Scheduler to the
specific server group.  
Defaults: Sticky Sessions Scheduler is disabled.  
Example:
```
# Enable sticky cookies
sticky;
sticky_secret "f00)9eR59*_/22";

srv_group persistent {
	server 10.10.0.1:8000;
	server 10.10.0.1:8080;
	server 10.10.0.1:8081;

	sticky_sessions;
}
```

`allow_failover` option allow Tempesta re-pin sessions to a new server if
the current pinned server went offline. Accident will be logged. Moving client
session from one server to another actually brakes session persistence, so
the backend application must support the feature.

> Note, that method does not allow to set different backup server groups for
> the same primary group in [Proxy pass](https://github.com/tempesta-tech/tempesta/wiki/Virtual-hosts-and-locations#proxy-pass).

First request in a client session to the server group will be forwarded to a 
server chosen by the group's load balances scheduler (_ratio_ or _hash_).
All the following requests to the server group will be forwarded to the same
server. 

**Reaction to server unavailability.** If server goes down (for a maintenance or
due to networking errors) client receives `502` responses. When the server
is back online it will continue serving this client.

Session persistence is the highest priority for the method. So if the whole
primary server group is offline new sessions will be pinned to a server in the
backup group if applied. Backup server will continue serving the client even
when the primary group is back online. That means that switching from backup
server group back to the primary group ends only after all the current
sessions pinned to backup server group are expired.

**Scheduling non-idempotent requests.** The scheduler has no special
processing of  _non-idempotent requests_ unlike _ratio_ scheduler.

**Compatibility with Load-Balancing schedulers.** Load distribution among server
is controlled by distributing the first request in the session. So group's
load balancing scheduler controls how sessions but not requests are distributed
among servers.

That also means that web applications with the only one entry point shouldn't
use _hash_ scheduler to prevent loading only one server from the server group.

# How to choose the best scheduler

There is no silver bullet, choice of the right scheduler depends on backend
application. Each scheduler have it's own restrictions and performance
recommendations as explained above. Here is a few examples that shows
schedulers in action.

Note, that examples below may be extended by enabling other TempestaFW options,
such as cache. But this is not the subject of this guide, which covers only
different types of schedulers.

## Example 1: Lot of servers with different services

In the situation when there is a lot of backend servers and each provides
the unique web service _HTTP tables_ is the only option. Put every server in
it's own group and add match rules to pick up the right server for every request.
Example:
```
srv_group foo { ... }
srv_group bar { ... }
srv_group buzz { ... }
...

vhost vh_foo {
	proxy_pass foo;
	...
}
vhost vh_bar {
	proxy_pass bar;
	...
}
vhost vh_buzz {
	proxy_pass buzz;
	...
}
...

http_chain {
	host == "foo.com"  -> vh_foo;
	host == "bar.com"  -> vh_bar;
	host == "buzz.com" -> vh_buzz;
	...
}
```

## Example 2: A/B Testing

_HTTP tables_ can also help to organize A/B testing. Group backends in two
groups depending on service version and use match rules to chose target group.
Example:
```
srv_group beta { ... }
srv_group stable { ... }
...
vhost vh_beta {
	# Forward to "stable" if "beta" is not available:
	proxy_pass beta backup=stable;
	...
}
vhost vh_stable {
	proxy_pass stable;
	...
}

http_chain {
	host == "beta.*" -> vh_beta;
			 -> vh_stable;
}
```

## Example 3: Lot of dynamic content in one web service

The service have a huge number of dynamic resources and access to every
resource is quite a slow operation requiring a lot of I/O or synchronization.
I.e. online docs: multiple users can access and modify shared resources.
_Hash_ scheduler is the best option in this case. Shared resource will be pinned
to specific server so all users working with the resource will be forwarded to
the same backend server.

To have optimal load distribution across all backends total number of resources
should be much bigger than total number of connections between backends and
TempestaFW.

Example:
```
srv_group lot_of_resources {
	server 10.10.0.1;
	server 10.10.0.2;
	server 10.10.0.3;
	...

	sched hash;
}
```

## Example 4: Mixed static and dynamic content

Backends providing static and dynamic content in the same time normally process
requests for static content much faster than dynamic ones. It is recommended to
divide backends in two groups: ones to handle static content and others for dynamic.
It is also possible to create two different groups with the same servers to
get independent scheduling contexts for static and dynamic content.
With that division _ratio_ scheduler performs much better and servers are loaded
more fairly. Example:
```
srv_group static {
	server 10.10.0.1;
	server 10.10.0.2;
	server 10.10.0.3;

	sched ratio dynamic;
}

# Use the same servers like in "static" group:
srv_group dynamic {
	server 10.10.0.1;
	server 10.10.0.2;
	server 10.10.0.3;

	sched ratio dynamic;
}
# OR
# Use other servers that provide the same service (better):
srv_group dynamic {
	server 10.10.0.4;
	server 10.10.0.5;
	server 10.10.0.6;

	sched ratio dynamic;
}

vhost vh_static {
	proxy_pass static;
	...
}
vhost vh_dynamic {
	proxy_pass dynamic;
	...
}

http_chain {
	uri == "/static/*" -> vh_static;
			   -> vh_dynamic;
}
```
The same configuration can be achieved with help of `vhost` directive:
```
srv_group static {
	server 10.10.0.1;
	server 10.10.0.2;
	server 10.10.0.3;

	sched ratio dynamic;
}
srv_group dynamic {
	server 10.10.0.4;
	server 10.10.0.5;
	server 10.10.0.6;

	sched ratio dynamic;
}

vhost vh_base {
	proxy_pass dynamic;
	location prefix "/static/" {
		proxy_pass static;
		...
	} 
	...
}

http_chain {
	-> vh_base;
}
```
