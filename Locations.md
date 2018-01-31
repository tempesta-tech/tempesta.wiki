Location is a way of grouping certain directives that are applied only
to that specific location. Location is defined by a string and a match
operator that are used to match the string against URL in requests.
The syntax is as follows:
```
location <OP> "<string>" {
	<directive>;
	...
	<directive>;
}
```

`<OP>` and `<string>` are specified the same way as defined in the
[Caching Policy](https://github.com/tempesta-tech/tempesta/wiki/Caching-Responses#caching-policy) section.

Multiple locations may be defined. Location directives are processed
strictly in the order they are defined in the configuration file.

Only
[caching policy](https://github.com/tempesta-tech/tempesta/wiki/Caching-Responses#caching-policy),
[nonidempotent](https://github.com/tempesta-tech/tempesta/wiki/Non-Idempotent-Requests) and
[headers modification](https://github.com/tempesta-tech/tempesta/wiki/Modify-HTTP-Messages)
directives can be grouped by the location directive. The directives defined
outside of any specific location are considered the default policy for
all locations.

Below is an example of location directive definition:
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
```

# Inheriting Location directives 

When locations are defined in the configuration, the URL of each request
is matched against strings specified in the location directives and using
the corresponding match operator. If a matching location is found, then
directives for that location are used against the request.

In case there's no matching location, or there's no directive in the location, 
default directives of that type are used against the request.

E.g. If caching policy directives are defined for current location, they will be used.
If no caching policy directives are found, then default caching policy directives
is used.

