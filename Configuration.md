Configuration file for TempestaFW is a simple text file. The file location 
is passed to TempestaFW kernel module as parameter and can't be changed
until the module is unloaded. See 
[Run & stop](https://github.com/tempesta-tech/tempesta/wiki/Run-&-Stop)
for complete instructions.

The configuration file is C-program-like: you must define something before
using it. E.g. a server group must be defined before it's first use in load
balancing rules:
```
srv_group static {
	server 10.10.0.1;
}
sched_http_rules {
	match static uri prefix "/static/";
}
```

Configuration directives are described on 
[TempestaFW Wiki pages](https://github.com/tempesta-tech/tempesta/wiki)
and the brief description is provided as
[a sample configration file](https://github.com/tempesta-tech/tempesta/blob/master/etc/tempesta_fw.conf).
