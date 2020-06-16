An example of the Quemu command line to run tiny VM suitable for Tempest FW:
```
qemu-system-x86_64 -s -machine dump-guest-core=on -enable-kvm -m 2048 \
                   -cpu host -smp cpus=2 -no-hpet -name tfw-test \
		   -drive file=/vm/debian9.img,format=raw \
		   -netdev tap,id=n1,vhost=on,queues=2,script=no \
		   -device virtio-net-pci,netdev=n1,mq=on,vectors=4 \
		   -boot order=cd,menu=on &
```

Read the Tempesta FW [benchmarks in a virtualized environment](https://github.com/tempesta-tech/tempesta/wiki/HTTP-transactions-performance).

## Networking

### virtio-net

It's recommended to use `virtio-net` networking for a VM running Tempesta FW.
`virtio-net` is a
[paravirtualization solution](https://www.redhat.com/en/blog/introduction-virtio-networking-and-vhost-net),
which is much faster than default emulation of `e1000` network adapter.
You can check that `virtio-net` was correctly setup by `ethtool -i`, e.g.
```shell
# ethtool -i ens2 | grep driver
driver: virtio_net
```
The example above uses `virtio-net`, or you can check the official
[Qemu documentation](https://wiki.qemu.org/Documentation/Networking) how to setup
it properly. Also you can use this example to configure a VM with `libvirt`:
```XML
<interface type='network'>
  <mac address='52:54:00:ea:4b:97'/>
  <source network='default'/>
  <model type='virtio'/>
  <address type='pci' domain='0x0000' bus='0x00' slot='0x02' function='0x0'/>
</interface>
```

### Multiqueue

Tempesta FW works in
[soft interrupt](https://www.kernel.org/doc/htmldocs/kernel-hacking/basics-softirqs.html)
Linux kernel threads (aka softirq). The same threads (`softirq`) is also used by the
Linux kernel firewall, netfilter. Each system CPU has it's own softirq context and
the most network processing logic, such as IP and TCP protocols processing or
network filtering, is done in 'local' CPU context, i.e. the Linux kernel does
it's best to not to access data structures from one CPU to another.

The best network performance can be achieved if a network adapter, even a virtual
one, uses separate queues to deliver network packets to the TCP/IP stack. The
queues are processed by the softirq kernel threads, so it makes sense to configure
a network adapter to use the number of the queues equal to the number of available
CPUs.

You can use configure a `virtio-net` virtual network interface to
[use separate queues](https://www.linux-kvm.org/page/Multiqueue)
for
[Qemu command line](https://fedoraproject.org/wiki/Features/MQ_virtio_net)
using the `vectors`, `queues`, and `mq=on` options as in the example above.

Or you can use following configuration for
[libvirt](https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/7/html/virtualization_tuning_and_optimization_guide/sect-virtualization_tuning_optimization_guide-networking-techniques):
```XML
<interface type='network'>
  <source network='default'/>
  <model type='virtio'/>
  <driver name='vhost' queues='N'/>
</interface>
```


## vCPU binding

A virtual machine is a normal Linux process, which can migrate from one CPU to
another. The migrations can hurt the VM performance by frequent CPU cache
invalidations and/or slower memory transfers on multi-processor (NUMA) systems.

[It's recommended](https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/7/html/virtualization_tuning_and_optimization_guide/sect-virtualization_tuning_optimization_guide-numa-numa_and_libvirt)
to bind VM CPUs to particular host system CPUS. You can do this with following
configuration for libvirt:
```XML
<vcpu cpuset='0-7'>8</vcpu>
  <cputune>
    <vcpupin vcpu='0' cpuset='0'/>
    <vcpupin vcpu='1' cpuset='1'/>
    <vcpupin vcpu='2' cpuset='2'/>
    <vcpupin vcpu='3' cpuset='3'/>
  </cputune>
```


## Interrupts

While using Tempesta FW inside VM (with hardware virtualization via KVM) it is worth
consider some issues regarding performance accounting. In particular, these issues are
noticeable during interrupts processing (including interprocess interrupts - IPI), writing
to special registers (MSR) and other events occurred during guest code execution, which
cause transitions between guest and hypervisor modes. To better understand these issues,
some basic details (regarding hardware virtualization as whole) must be covered. Hardware
support for virtualization in Intel processors is provided by a operations called `VMX`
operations. There are `VMX root` operation (which hypervisor run in) and `VMX non-root`
operation (for guest software). VM-entry transitions is `VMX root => VMX non-root`.
VM-exit transitions is `VMX non-root => VMX root`. In `VMX non-root` mode certain
instructions and events cause VM-exits to the hypervisor. VMX non-root operation and
`VMX` transitions are controlled by a data structure called a virtual-machine control
structure (`VMCS`). A hypervisor could use a different VMCS for each virtual machine (VM)
that it supports. For a VMs with multiple processors (VCPUs), QEMU-KVM hypervisor use
different VMCS for each VCPU.  

If, for example, consider IPI processing in VM guest - on Intel processors with `x2APIC`
support, IPI generation is simply write operation into some address of model specific
registers (MSR), which (in QEMU-KVM hypervisor) causes a VM-exit on IPI source CPU.
IPI receiving also causes VM-exit - at least on Intel processors without `posted-interrupt`
(so called `APICv`) support.  

At the same time, KVM uses domain model for `performance monitoring counters`
(PMC) virtualization, which implies saving and restoring of relevant PMC registers
only while execution switching between different guests, and not save/restore PMC
registers during VM-exit/VM-entry in context of one current guest. So, in case of
IPI receiving on target CPU we collect PMC not only for guest's operations, but also
for hypervisor operations (between VM-exit and VM-entry). As a result, performance
measurement for IPI-handler inside guest (e.g. via `perf`) will account not only
IPI-handler processing in guest but also IPI-handler processing on host (on behalf
of guest IPI) on target CPU. This effect, may appear not only during IPI processing,
but also in other guest operations, which require VM-exit into hypervisor.

Processing of interrupts in non-root mode (on Intel processors with VMX supported)
can be accelerated in KVM, if processor has virtualized APIC support (`APICv`,
including `posted-interrupt`). In this case on target CPU, which receives interrupt
in non-root mode, VM-exit does not occur and processor will pass interrupt to the
guest on its own, without hypervisor intervention. APICv support can be checked in
special `Capability Reporting VMX registers` of MSR; the following bits must be set
for `Intel 64` architecture: 
* Activate secondary controls (bit 63 of `IA32_VMX_PROCBASED_CTLS`)
* Virtualize APIC accesses (bit 32 of `IA32_VMX_PROCBASED_CTLS2`)
* APIC-register virtualization (bit 40 of `IA32_VMX_PROCBASED_CTLS2`)
* Virtual-interrupt delivery (bit 41 of `IA32_VMX_PROCBASED_CTLS2`)
* Process posted interrupts (bit 39 of `IA32_VMX_TRUE_PINBASED_CTLS`
if bit 55 is set in `IA32_VMX_BASIC`; otherwise - bit 39 of `IA32_VMX_PINBASED_CTLS`)

besides, kernel must be built with `CONFIG_X86_LOCAL_APIC` enabled and `kvm_intel`
kernel module must be loaded with parameter `enable_apicv` = `Y` (default: `N`).
The values of specified bits can be read via `rdmsr` utility (package `msr-tools`):
```
rdmsr [options] <register_address>
```
Registers specified above have following addresses:
* IA32_VMX_BASIC: `0x480`
* IA32_VMX_PROCBASED_CTLS: `0x482`
* IA32_VMX_PROCBASED_CTLS2: `0x48B`
* IA32_VMX_PINBASED_CTLS: `0x481`
* IA32_VMX_TRUE_PINBASED_CTLS: `0x48D`

For automation of cumbersome process of bits calculation -
[tempesta/scripts/check_conf.pl](https://github.com/tempesta-tech/tempesta/blob/master/scripts/check_conf.pl) can be used.

Detailed information about `Capability Reporting VMX registers` and
their connection with VM-execution control can be found in
[Intel® 64 and IA-32 Architectures Software Developer’s Manual: Volume 3](https://software.intel.com/en-us/download/intel-64-and-ia-32-architectures-sdm-combined-volumes-3a-3b-3c-and-3d-system-programming-guide) (Sections 35.1, 24.6.1, 24.6.2, Appendix A.3).

Regarding of Tempesta FW performance inside VM - also VCPU-CPU mapping may be
considered. In QEMU-KVM hypervisor each VM is separate QEMU process on host. Each
VCPU (in VMX/KVM) - is a thread of corresponding QEMU process. These threads are
distributed on host CPUs and between them by host Linux scheduler like any other
usual thread/process in OS. In default configuration, VCPUs of virtual machine are
not pinned to any CPU and can be distributed between all of them (regardless of VCPUs
count specified in `-smp` QEMU option). E.g. if we defined two VCPU for guest VM on
the host with four CPUs, then any of these two VCPU can be executed on any of host
CPUs. Besides, due to free distribution between all host CPUs, situations with several
VCPUs on one CPU processing often could occur.
  
To avoid this default behavior there is variant of pinning guest's all VCPUs to host's
CPUs (e.g. via `libvirt` command `virsh vcpupin <VM> <VCPU> <CPU>`). However, result
of such pinning, during Tempesta FW testing under load, demonstrates the same
performance (at least in `'requests per second'`value) compared against not pinned VCPUs.
It seems that host Linux scheduler's balancer effectively distribute not pinned VCPUs
(QEMU threads) between host CPUs; pinning is necessary only when some workloads are
already pinned for particular host CPUs, so we need manually distribute (pin) all
workloads in this case - to gain maximum performance.
