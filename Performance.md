The chapter descibes performance benchmarks, the results itself as well as
scenarios to reproduce the results.

TODO: TLS benchmarks, depends on
[TLS performance extensions, #614](https://github.com/tempesta-tech/tempesta/issues/614).


# Tips for Linux performance settings

## CPU

* Set `/sys/devices/system/cpu/cpuX/cpufreq/scaling_governor` for all CPUs to
  `performance`
* Set `processor.max_cstate=0 intel_idle.max_cstate=0` for the Linux kernel boot
  parameters


# Resources

* [Brendan Gregg's blog: Linux performance](http://www.brendangregg.com/linuxperf.html)
* [Optimizing web servers for high throughput and low latency](https://blogs.dropbox.com/tech/2017/09/optimizing-web-servers-for-high-throughput-and-low-latency/),
  Dropbox, 2017.
