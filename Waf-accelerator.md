# WAF acceleration

We've been developing a
[quite advanced WAF](http://tempesta-tech.com/services.html#net)
([Web Application Firewall](https://en.wikipedia.org/wiki/Web_application_firewall))
since 2013. When the first version of the WAF was release, we learnt an
important lesson: *there are inevitable trade-off - WAFs are either accurate in
their security checks or fast, not the both.* Of course good WAF must not pass
attacks, i.e. it must run tons of heavy-weight logic to do its tasks well.
So it's not rare to see peak performance for strong WAFs as just like 50Mbps,
which surely not enough in modern Internet, especially with IoT in mind.
Moreover, due to the low performance, the WAFs are attractive targets for DDoS
attack. Having the problems in mind we came to **WAF acceleration** conception
in Tempesta FW design.


## WAF performance issues

A good WAF must deeply analyze HTML and XML, use many regular expressions and
complex machine learning technologies. All the things are quite heavy. As an
example consider a graph from our study on regular expressions performance
for the WAF. The figure at the below shows performance degradation of the WAF,
built on top of Nginx, if it runs regular expression rules using the fastest
regular expression libraries, PCRE-JIT or
[Intel HyperScan](https://www.hyperscan.io/). That time we came to 15,000 HTTP
requests per second on 24 cores, which wasn't good of course.

![](regex_perf.png)
