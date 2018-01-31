> Note: The feature is [implemented and scheduled for upcoming 0.5 release](https://github.com/tempesta-tech/tempesta/pull/872) but not available in current master.

TempestaFW can modify, add and remove HTTP headers before forwarding messages to recipient. Both request and response messages can be modified.

***

Append a new header to HTTP request before forwarding it to backend server:
```
req_hdr_add <NAME> <VALUE>;
```
`NAME` - Header name;  
`VALUE` - Value of header.  
Existing headers with the same name won't be removed or modified, instead a new header will be added with the user
defined value.  
Example:
```
req_hdr_add X-Forwarded-Host "mydomain.com";
```

***

Modify an existing header of HTTP request before forwarding it to backend server:
```
req_hdr_set <NAME> <VALUE>;
```
`NAME` - Header name;  
`VALUE` - Value of header, optional.  
 Unlike `req_hdr_add`, all existing headers of the same name are removed from the message and, if VALUE` is specified, a new header with the specified `VALUE` is added.  
Example:
```
req_hdr_set Host "mydomain-protected.com"
```

***

Same modifications can be configured for responses:
```
resp_hdr_add <NAME> <VALUE>;
resp_hdr_set <NAME> <VALUE>;
```

***

Up to 64 directives may be specified for each of request and response. The directives can be grouped by locations as defined in the 
[Locations](https://github.com/tempesta-tech/tempesta/wiki/Locations) section.