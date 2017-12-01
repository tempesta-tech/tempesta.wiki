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

Only caching policy directives and the `nonidempotent` directive may
currently be grouped by the location directive. The directives defined
outside of any specific location are considered the default policy for
all locations.

When locations are defined in the configuration, the URL of each request
is matched against strings specified in the location directives and using
the corresponding match operator. If a matching location is found, then
caching policy directives for that location are matched against the URL.

In case there's no matching location, or there's no matching caching
directive in the location, the default caching policy directives are
matched against the URL.

If a matching caching policy directive is not found, then the default
action is to skip the cache - do not serve requests from cache, and
do not store responses in cache.

Below is an example of location directive definition:
```
cache_bypass suffix ".php";
cache_fulfill suffix ".mp4";

location prefix "/static/" {
	cache_bypass prefix "/static/dynamic_zone/";
	cache_fulfill * *;
}
location prefix "/society/" {
	cache_bypass prefix "/society/breaking_news/";
	cache_fulfill suffix ".jpg" ".png";
	cache_fulfill suffix ".css";
	nonidempotent GET prefix "/society/users/";
}
```