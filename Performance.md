The chapter describes performance benchmarks, the results itself as well as
scenarios to reproduce the results.

## Benchmarks

1. [HTTP cache performance](HTTP-cache-performance)
2. [Tempesta TLS handshakes performance](HTTPS-performance)
3. [HTTP transactions performance](HTTP-transactions-performance)
   under [KVM with no vAPIC](Hardware-virtualization-performance)


## Intelpocalypse

Opposite to traditional user-space HTTP proxies like HAproxy or Nginx,
Tempesta FW works in kernel space, so it doesn't pay the price for heavyweight
prevention of [Meltdown](https://meltdownattack.com/meltdown.pdf) and
[MDS (aka ZombieLoad)](https://www.intel.com/content/www/us/en/architecture-and-technology/mds.html)
Intel vulnerabilities.

The most price for the user-space daemons comes from
[Kernel page table isolation (KPTI)](https://en.wikipedia.org/wiki/Kernel_page-table_isolation)
which degrades Nginx performance up to
[20%](https://www.phoronix.com/scan.php?page=article&item=linux-419-mitigations&num=4).

There are no context switches for Tempesta FW, so there is no extra cost to be
Metdown and MDS safe.


## Tips for Linux performance settings

### Kernel configuration

* turn on `CONFIG_PREEMPT_NONE` to eliminate preemption management overhead.
* switch off `CONFIG_FRAME_POINTER`
* Switch off debugging facilities, e.g. `CONFIG_DEBUG_KMEMLEAK` and `CONFIG_KASAN`.
  Check all the `CONFIG_DEBUG` options in your `.config`.

### CPU

* Set `/sys/devices/system/cpu/cpuX/cpufreq/scaling_governor` for all CPUs to
  `performance`
* Set `processor.max_cstate=0 intel_idle.max_cstate=0` for the Linux kernel boot
  parameters
* Disable Turbo Boost, Hyper Threading and Enhanced Intel Speedstep Tech in BIOS
* All the CPUs participating in the workload must be in `isolcpus`

### NIC

* If you have a Mellanox ConnectX network adapter, the make sure you use a
  [EN](https://network.nvidia.com/products/ethernet-drivers/linux/mlnx_en/) or
  [OFED](https://network.nvidia.com/products/infiniband-drivers/linux/mlnx_ofed/) driver.


### Linux services

* Turn off IRQbalance
* Turn off Network manager


## Resources

* [Brendan Gregg's blog: Linux performance](http://www.brendangregg.com/linuxperf.html)
* [Optimizing web servers for high throughput and low latency](https://blogs.dropbox.com/tech/2017/09/optimizing-web-servers-for-high-throughput-and-low-latency/),
  Dropbox, 2017.
* [Intelpocalypse: goodbye fast system calls](https://medium.com/@krizhanovsky/intelpocalypse-goodbye-fast-system-calls-a0824683d67e)
* [Benchmarking Methodology for Network Security Device Performance](https://datatracker.ietf.org/doc/html/draft-ietf-bmwg-ngfw-performance) (an RFC draft).
* [Linux ACL Performance Analysis](https://netdevconf.info/0x15/session.html?Linux-ACL-Performance-Analysis)
* [NVIDIA performance tuning for Mellanox adapters](https://enterprise-support.nvidia.com/s/article/performance-tuning-for-mellanox-adapters)
