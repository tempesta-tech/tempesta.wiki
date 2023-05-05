# Content caching issues

If tempesta-fw is serving WordPress backend with caching enabled, make sure you've added `Cache-Control: max-age=X` headers to upstream responses, where X is recommended to be
- X=1 for dynamic content
- X=60 for content that changes relatively rare (few times per day)
- X=3600 for content that never changes (static resources with unique names)

# Square braces in cookie names

Web standards disallow ["separator" symbols](https://www.rfc-editor.org/rfc/rfc2616#section-2.2)
in [cookie names](https://www.rfc-editor.org/rfc/rfc6265.html#section-4.1.1), but WordPress
may produce cookies with square braces in their names.

In default configuration tempesta-fw will reject requests with such cookie names
with `HTTP 400 Bad Request` response. However this can be adjusted by setting custom
cookie name [character set](HTTP-security#custom-character-sets).

Here is an example of cookie names with RFC-compliant token character set extended
by `[]` symbols (Note: this would also affect other places that rely on "token" symbol set
like including HTTP method name, header values and many more that are referred as `token`
in HTTP specification):

```
http_token_brange 0x21 0x23-0x27 0x2a-0x2b 0x2d-0x2e 0x30-0x39 0x41-0x5b 0x5d-0x7a 0x7c 0x7e
```

# Force https proto
To avoid problem with mixed content you need to force WP work over https protocol. 
To ensure WP will work over https just add line to config:

```
req_hdr_add X-Forwarded-Proto "https";
```

# HTTP Method Override
To allow overriding HTTP methods for Wordpress must be used`http_method_override_allowed`
directive (can be found on [HTTP-security](https://github.com/tempesta-tech/tempesta/wiki/HTTP-security) wiki page):
```
frang_limits {
        http_method_override_allowed true;
        http_methods POST GET PUT;
}
```