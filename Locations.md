Virtual hosts and locations are a way of grouping certain directives that are applied only
to requests which satisfy certain criteria. Virtual host is defined as follows:
```
vhost NAME {
	<directive>;
	...
	<directive>;
}
```                                                                                                                                                                                                          
NAME is a unique identifier of virtual host that may be used to refer it from HTTP scheduler
(see [Scheduling and Load Balancing](https://github.com/tempesta-tech/tempesta/wiki/Scheduling-and-Load-Balancing)).

Location is defined by a string and a match operator that are used to match the string against
URL in requests. The syntax is as follows:
```
location <OP> "<string>" {
	<directive>;
	...
	<directive>;
}
```

`<OP>` and `<string>` are specified the same way as defined in the
[Caching Policy](https://github.com/tempesta-tech/tempesta/wiki/Caching-Responses#caching-policy) section.

Multiple virtual hosts and locations may be defined and are processed strictly in the order they
are defined in the configuration file. Virtual host directive block can include location directive block. 

Only
[caching policy](https://github.com/tempesta-tech/tempesta/wiki/Caching-Responses#caching-policy),
[nonidempotent](https://github.com/tempesta-tech/tempesta/wiki/Non-Idempotent-Requests),
[headers modification](https://github.com/tempesta-tech/tempesta/wiki/Modify-HTTP-Messages) and
`proxy_pass` (see below) directives can be grouped by the `vhost` and `location` directives.

Below is an example of virtual host and location directive definition:
```
cache_bypass suffix ".php";
cache_fulfill suffix ".mp4";

location prefix "/static/" {
	cache_bypass prefix "/static/dynamic_zone/";
	cache_fulfill * *;
	resp_hdr_add Expires "Thu, 15 Apr 2020 20:00:00 GMT"
}

location prefix "/society/" {
	cache_bypass prefix "/society/breaking_news/";
	cache_fulfill suffix ".jpg" ".png";
	cache_fulfill suffix ".css";
	nonidempotent GET prefix "/society/users/";
}

vhost app {
	location prefix "?" {
		nonidempotent GET prefix "/users/";
		resp_hdr_add Cache-Control "no-cache";
	}
	location prefix "/static/" {
		cache_fulfill suffix ".jpg" ".png";
		req_hdr_set Host "example3.com";
	}
	cache_fulfill * *;
}
```

# Inheriting Location directives 

The directives defined inside of particular virtual host but outside of any specific location are
considered the default policy for that virtual host. There is a special virtual host called "default".
All virtual host internal directives (specified above) defined outside of any virtual host, are added
to the default virtual host implicitly. Also the location directives defined outside of any specific
virtual host are considered the policies of default virtual host. The directives defined
outside of any specific location and any specific virtual host are belong to default policy of
default virtual host and considered the global default policy (location) for all virtual hosts
and locations.

When locations are defined in the configuration (in specific or default virtual host),
the URL of each request for that virtual host is matched against strings specified in
the location directives and using the corresponding match operator. If a matching location
is found, then directives for that location are used against the request.

In case there's no matching location, or there's no directive in the location, the directives
of that type of default location for current virtual host are used against the request.

E.g. if caching policy directives are defined for some location of request' virtual host, they
will be used. If no caching policy directives are found, then caching policy directives of default
location of request's virtual host is used. If no caching policy are found in default location of
particular virtual host, then caching policy of global default location is used.

# Proxy pass

Directive `proxy_pass` is used in `vhost` and `location` directive blocks to specify server groups
to which requests for current virtual host and/or location must be sent. The syntax is as follows:                                                                                                                                                                                                    
```
proxy_pass GROUP [backup=BKP_GROUP];
```
GROUP is the reference to a previously defined 'srv_group'.

BKP_GROUP is the reference to a previously defined backup 'srv_group' (optional parameter). Requests
will be sent to backup BKP_GROUP (if specified), if none of the servers in specified GROUP are available.
Example:
```                                                                                                                                                                                                    
proxy_pass heavy backup=bkp_grp;
```
Directive proxy_pass is mandatory for virtual host and location directive blocks. For explicit
default virtual host directive (and included locations) only `proxy_pass` directives with `default`
server group is allowed to be specified (or `proxy_pass` directive may be absent at all). For
implicit default virtual host - `proxy_pass` directive is not allowed (since default virtual host
must point to default server group).
