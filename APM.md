Application Performance Monitoring module in TempestaFW is used to measure turnaround time (to server and back) of HTTP message. Also minimum, maximum, median, and average times are calculated via APM, as well as 50th, 75th, 90th, 95th, and 99th percentiles. This data are measured per each server and used to display in per-server statistics (see [servers statistics page](https://github.com/tempesta-tech/tempesta/wiki/Servers-statistics)) and for server's weight calculation in load balancing (see ratio scheduler on [load balancing page](https://github.com/tempesta-tech/tempesta/wiki/Scheduling-and-Load-Balancing)).
APM module has two configuration parameters, which could be specified via following directive:
```
apm_stats <timeframe> <scale>;
```
* `<timeframe>` is a time window (in seconds) for which statistics specified above are calculated; default value: 300, minimum: 60, maximum: 3600.
* `<scale>` is a granularity of data calculation (count of intervals in specified time window); default value: 5, minimum: 1, maximum: 50.

Example:
```
apm_stats 500 20;
```