# Common requirements

* **x86-64 Haswell** or later CPU. Tempesta FW requires **SSE 4.2** and 
  **2MB huge pages** enabled. **AVX2** significantly improves performance of
  strings processing, but this is not the mandatory. Also
  [large integer arithmetic](https://www.intel.com/content/dam/www/public/us/en/documents/white-papers/large-integer-squaring-ia-paper.pdf)
  improves TLS performance. Check **sse4\_2**, **pse**, **avx2**, **bmi**, and
  **adx** flags respectively in your /proc/cpuinfo;
* At least **2GB RAM**;
* **RSS** capable network adapter;
* Filesystem with `fallocate(2)` system call (e.g. **ext4**, **btrfs** or 
  **xfs**);
* Linux Kernel 4.9.35 with TempestaFW patches. Required patches are small
  and can be found in 
  [TempestaFW Github repository](https://github.com/tempesta-tech/tempesta/blob/master/linux-4.9.35.patch).
  Alternatively kernel sources with the patches applied are available in
  [the separate repository](https://github.com/tempesta-tech/linux-4.9.35-tfw).

Currently Debian Stretch is the only officially supported GNU/Linux distribution.


# Kernel Configuration

Tempesta requires that the following Linux kernel configuration options are
switched on:

* CONFIG\_SLUB
* CONFIG\_SECURITY
* CONFIG\_SECURITY\_NETWORK
* CONFIG\_SECURITY\_TEMPESTA
* CONFIG\_DEFAULT\_SECURITY\_TEMPESTA
* CONFIG\_DEFAULT\_SECURITY="tempesta"

We suggest that CONFIG\_PREEMPT\_NONE is used for better throughput. However,
please use CONFIG\_PREEMPT\_VOLUNTARY for debugging since this mode causes
additional stress to synchronization of several algorithms. Also note that
CONFIG\_PREEMPT is not supported at all.


# Prerequisite packages

* [Perl Template-Toolkit](https://metacpan.org/pod/Template::Toolkit)
  You can find the package as `perl-Template-Toolkit` in Fedora/CentOS or
  `libtemplate-perl` in Debian-based system.
