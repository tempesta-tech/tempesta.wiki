The chapter descibes performance benchmarks, the results itself as well as
scenarios to reproduce the results.

TODO: TLS benchmarks, depends on
[TLS performance extensions, #614](https://github.com/tempesta-tech/tempesta/issues/614).


# Intelpocalypse

Opposite to traditional user-space HTTP proxies like HAproxy or Nginx,
Tempesta FW works in kernel space, so it doesn't pay the price for heavyweight
prevention of [Metdown](https://meltdownattack.com/meltdown.pdf) and
[MDS (aka ZombieLoad)](https://www.intel.com/content/www/us/en/architecture-and-technology/mds.html)
Intel vulnerabilities.

The most price for the user-space daemons comes from
[Kernel page table isolation (KPTI)](https://en.wikipedia.org/wiki/Kernel_page-table_isolation)
which degrades Nginx performance up to
[20%](https://www.phoronix.com/scan.php?page=article&item=linux-419-mitigations&num=4).

There are no context switches for Tempesta FW, so there is no extra cost to be
Metdown and MDS safe.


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
* [Intelpocalypse: goodbye fast system calls](https://medium.com/@krizhanovsky/intelpocalypse-goodbye-fast-system-calls-a0824683d67e)
