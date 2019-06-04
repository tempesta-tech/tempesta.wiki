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
* Linux Kernel with the small Tempesta FW's patch. Please see
  [instructions](https://github.com/tempesta-tech/tempesta/wiki/Install-from-Sources#obtain-kernel-sources)
  to build the patched Linux kernel.

Currently Debian Stretch is the only officially supported GNU/Linux distribution.

## Virtualization

Check [supported virtualization types](https://github.com/tempesta-tech/tempesta/wiki/Clouds)
if you want to run Tempesta FW inside a virtual machine.
[QEMU](https://www.qemu.org/) is the most tested VM. There were complains about
[VirtualBox](https://www.virtualbox.org/) support of necessary CPU flags from
a host system.

Since Tempesta FW uses advanced CPU features, please make sure that your VM
properly exports the CPU featrues. For QEMU you can do this with `-cpu host`
command line option.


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
