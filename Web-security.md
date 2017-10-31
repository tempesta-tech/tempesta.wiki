Temepsta FW isn't a feature full WAF (Web Application Firewall), but rather a
WAF accelerator which can offload several checks from other WAFs and load
balance traffic among WAF cluster building multi-gigabit filtering
installation.

# Injection attacks

The most famous injection attacks are XSS and SQL injections. A classic example
of passive XSS attack (requiring a client to click a malicious link) is

    http://www.site.com/page.php?var=<script>alert('xss');</script>

It worth to mention that XSS attack also can use Cookie, Referer or Host headers.

Tempesta FW verifies URI and all HTTP headers against allowed by the RFC
alphabet. In particular, characters `<` and `>` aren't allowed by the RFC, and
so a request containing such URI will be blocked by Tempesta FW. In next 1.0
release Tempesta FW is
[going to implement](https://github.com/tempesta-tech/tempesta/issues/628)
custom alphabets for HTTP fields.


# HTTP Response Splitting

[HTTP Response Splitting](https://www.owasp.org/index.php/HTTP_Response_Splitting)
is also a type of injection attacks, so it can be mitigated by strong alphabet
validation. Besides the input validation Tempesta FW counts number of requests
and responses and warns a system administrator if they don't match, i.e. the
attack took place.
