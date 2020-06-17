In this test a load generator establishes a new TCP connection with an HTTP
server for each HTTP request. I.e. all the HTTP requests contain header
```
Connection: close
```
The main purpose of the test is to cause significant load onto the Linux
TCP/IP stack and check how the stack and Tempesta FW scale. In this test case
we run Tempesta FW and Nginx inside a virtual machine.


# Virtualization

The single step of the benchmark involves only 2 HTTP messages processing, while,
generally speaking, there are 3 TCP connection handshake segments, 4 connection
closing segments, and 2 ACK segnement (the TCP/IP stack coalesces some of the
segments though). The main property of the benchmark is processing many small
packets.

While the most basic VM setup can easily deliver 10Gbps throughput,
many small packets is a well-known problem for the modern virtualization solutions.
See [Hardware virtualization performance](https://github.com/tempesta-tech/tempesta/wiki/Hardware-virtualization-performance)
wiki page for recommendations how to efficiently set up a virtual machine for such
workloads.


# The misbeliefs

There is a misbelief that the Linux kernel TCP/IP stack does not scale.
The **'not scale'** could be even 4 CPUs. For example watch this
[video from F5](https://www.youtube.com/watch?v=d0vPUwJT1mw) or see the
[F-stack benchmarks](https://github.com/F-Stack/f-stack#nginx-testing-result)
which shows that Nginx can scale only for 40% from 1 CPU to 12!

There are discussion issues:
* [in Tempesta FW](https://github.com/tempesta-tech/tempesta/issues/1415)
* and [F-stack](https://github.com/F-Stack/f-stack/issues/519)

The most our concern about the benchmarks was the ansence of the tests data and
generally unability to reproduce the benchmarks. In this page we do our best to
provide as much data as possible to get the **reporoducable results**. _We appreciate
if you [file an issue](https://github.com/tempesta-tech/tempesta/issues/new/choose)
in case of the inability to reproduce the results._


# VM-to-VM on the same host

_TODO plot a results table and a graph for 1 CPU, 2 CPUs and 4 CPUs SUT tests._

## The server

* [Intel Xeon CPU E3-1240v5](https://ark.intel.com/content/www/us/en/ark/products/88176/intel-xeon-processor-e3-1240-v5-8m-cache-3-50-ghz.html) (4 cores, 8 hyperthreads)
* 32GB RAM
* Mellanox ConnectX-2 Ethernet 10Gbps network adapter
* Debian 9.12 (Linux 4.19.0-0.bpo.8-amd6)


## VMs

Two virtual KVM machines were deployed on the server. The number of virtual
CPUs for them were changed between the tests using `libvirt` interface, e.g.
for 4 CPUs:
```
<vcpu placement='static'>4</vcpu>
```
Both the VMs use `virtio-net` NICs:
```
# ethtool -i ens2|grep driver
driver: virtio_net
```
To be more precise the machines are running with following options
(`Debian9` is the load generator and `TempestaPerfTest` is the system under the
test):
```
# ps -waef|grep 'Debian9\|TempestaPerfTest'
root     11979 15567  0 21:14 pts/0    00:00:00 grep Debian9\|TempestaPerfTest
libvirt+ 22528     1 29 16:16 ?        01:27:31 qemu-system-x86_64 -enable-kvm -name guest=Debian9,debug-threads=on -S -object secret,id=masterKey0,format=raw,file=/var/lib/libvirt/qemu/domain-74-Debian9/master-key.aes -machine pc-i440fx-2.8,accel=kvm,usb=off,dump-guest-core=off -cpu Skylake-Client,+ds,+acpi,+ss,+ht,+tm,+pbe,+dtes64,+monitor,+ds_cpl,+vmx,+smx,+est,+tm2,+xtpr,+pdcm,+osxsave,+tsc_adjust,+clflushopt,+pdpe1gb -m 2048 -realtime mlock=off -smp 4,sockets=4,cores=1,threads=1 -uuid bca6ec61-316d-464e-8fc4-b67054bb26ba -display none -no-user-config -nodefaults -chardev socket,id=charmonitor,path=/var/lib/libvirt/qemu/domain-74-Debian9/monitor.sock,server,nowait -mon chardev=charmonitor,id=monitor,mode=control -rtc base=utc,driftfix=slew -global kvm-pit.lost_tick_policy=delay -no-hpet -no-shutdown -global PIIX4_PM.disable_s3=1 -global PIIX4_PM.disable_s4=1 -boot strict=on -device ich9-usb-ehci1,id=usb,bus=pci.0,addr=0x3.0x7 -device ich9-usb-uhci1,masterbus=usb.0,firstport=0,bus=pci.0,multifunction=on,addr=0x3 -device ich9-usb-uhci2,masterbus=usb.0,firstport=2,bus=pci.0,addr=0x3.0x1 -device ich9-usb-uhci3,masterbus=usb.0,firstport=4,bus=pci.0,addr=0x3.0x2 -device virtio-serial-pci,id=virtio-serial0,bus=pci.0,addr=0x4 -drive file=/var/lib/libvirt/images/tempesta-perf-test-clone.qcow2,format=qcow2,if=none,id=drive-virtio-disk0 -device virtio-blk-pci,scsi=off,bus=pci.0,addr=0x5,drive=drive-virtio-disk0,id=virtio-disk0,bootindex=1 -fsdev local,security_model=passthrough,id=fsdev-fs0,path=/opt/tempesta/tempesta-vm -device virtio-9p-pci,id=fs0,fsdev=fsdev-fs0,mount_tag=tempesta,bus=pci.0,addr=0x7 -netdev tap,fd=28,id=hostnet0,vhost=on,vhostfd=30 -device virtio-net-pci,netdev=hostnet0,id=net0,mac=52:54:00:ea:4b:97,bus=pci.0,addr=0x2 -chardev pty,id=charserial0 -device isa-serial,chardev=charserial0,id=serial0 -add-fd set=2,fd=32 -chardev file,id=charserial1,path=/dev/fdset/2,append=on -device isa-serial,chardev=charserial1,id=serial1 -chardev socket,id=charchannel0,path=/var/lib/libvirt/qemu/channel/target/domain-74-Debian9/org.qemu.guest_agent.0,server,nowait -device virtserialport,bus=virtio-serial0.0,nr=1,chardev=charchannel0,id=channel0,name=org.qemu.guest_agent.0 -device usb-tablet,id=input0,bus=usb.0,port=1 -device virtio-balloon-pci,id=balloon0,bus=pci.0,addr=0x6 -msg timestamp=on
libvirt+ 31137     1  7 20:01 ?        00:05:38 qemu-system-x86_64 -enable-kvm -name guest=TempestaPerfTest,debug-threads=on -S -object secret,id=masterKey0,format=raw,file=/var/lib/libvirt/qemu/domain-75-TempestaPerfTest/master-key.aes -machine pc-i440fx-2.8,accel=kvm,usb=off,dump-guest-core=off -cpu Skylake-Client,+ds,+acpi,+ss,+ht,+tm,+pbe,+dtes64,+monitor,+ds_cpl,+vmx,+smx,+est,+tm2,+xtpr,+pdcm,+osxsave,+tsc_adjust,+clflushopt,+pdpe1gb -m 2048 -realtime mlock=off -smp 4,sockets=4,cores=1,threads=1 -uuid ead2372f-af65-47d2-9d1a-e83e286c159f -display none -no-user-config -nodefaults -chardev socket,id=charmonitor,path=/var/lib/libvirt/qemu/domain-75-TempestaPerfTest/monitor.sock,server,nowait -mon chardev=charmonitor,id=monitor,mode=control -rtc base=utc,driftfix=slew -global kvm-pit.lost_tick_policy=delay -no-hpet -no-shutdown -global PIIX4_PM.disable_s3=1 -global PIIX4_PM.disable_s4=1 -boot strict=on -device ich9-usb-ehci1,id=usb,bus=pci.0,addr=0x3.0x7 -device ich9-usb-uhci1,masterbus=usb.0,firstport=0,bus=pci.0,multifunction=on,addr=0x3 -device ich9-usb-uhci2,masterbus=usb.0,firstport=2,bus=pci.0,addr=0x3.0x1 -device ich9-usb-uhci3,masterbus=usb.0,firstport=4,bus=pci.0,addr=0x3.0x2 -device virtio-serial-pci,id=virtio-serial0,bus=pci.0,addr=0x4 -drive file=/var/lib/libvirt/images/tempesta-perf-test.qcow2,format=qcow2,if=none,id=drive-virtio-disk0 -device virtio-blk-pci,scsi=off,bus=pci.0,addr=0x5,drive=drive-virtio-disk0,id=virtio-disk0,bootindex=1 -fsdev local,security_model=passthrough,id=fsdev-fs0,path=/opt/tempesta/tempesta-vm -device virtio-9p-pci,id=fs0,fsdev=fsdev-fs0,mount_tag=tempesta,bus=pci.0,addr=0x7 -netdev tap,fd=27,id=hostnet0,vhost=on,vhostfd=30 -device virtio-net-pci,netdev=hostnet0,id=net0,mac=52:54:00:cb:dd:d9,bus=pci.0,addr=0x2 -chardev pty,id=charserial0 -device isa-serial,chardev=charserial0,id=serial0 -add-fd set=2,fd=32 -chardev file,id=charserial1,path=/dev/fdset/2,append=on -device isa-serial,chardev=charserial1,id=serial1 -chardev socket,id=charchannel0,path=/var/lib/libvirt/qemu/channel/target/domain-75-TempestaPerfTest/org.qemu.guest_agent.0,server,nowait -device virtserialport,bus=virtio-serial0.0,nr=1,chardev=charchannel0,id=channel0,name=org.qemu.guest_agent.0 -device usb-tablet,id=input0,bus=usb.0,port=1 -device virtio-balloon-pci,id=balloon0,bus=pci.0,addr=0x6 -msg timestamp=on
```

### The load generation VM

Debian 9.12, Linux kernel 4.19.0. Only this non-standard `sysctl` was used
```
sysctl -w net.ipv4.tcp_tw_recycle=1
sysctl -w net.ipv4.tcp_tw_reuse=1
sysctl -w net.ipv4.tcp_fin_timeout=1                                           
```
to faster release sockets between the tests. (Otherwise a test running, while
there are still many `TIME-WAIT` sockets from a previous test, stucks on
looping in `__inet_check_established()`).

## Benchmark tool

The [Apache HTTP server benchmarking tool](https://httpd.apache.org/docs/2.4/programs/ab.html)
, `ab`, is still a single-threaded tool, which doesn't suite to benchmark
high performance multi-process/thread HTTP servers.
Moreover, `ab -n 100000 -c 10000` can't efficiently handle 10K and more connections,
so Nginx and Tempesta FW are underutilized.

For the non-keepalive test we used [wrk](https://github.com/wg/wrk) with
`-H 'Connection: close'` command line attribute option.


### The system under test (SUT) VM

Debian 9.12, Tempesta kernel 4.14.32-tfw.

Following `sysctl` settings were used for the VM:
```
sysctl -w net.ipv4.tcp_max_tw_buckets=1000
sysctl -w net.ipv4.tcp_max_orphans=1000
sysctl -w net.ipv4.tcp_syncookies=1
sysctl -w net.ipv4.tcp_tw_reuse=1
sysctl -w net.ipv4.tcp_fin_timeout=1
sysctl -w net.ipv4.tcp_autocorking=1
```
Plus to these settings, Tempesta FW's start script implies following `sysctl`'s:
```shell
# Tempesta builds socket buffers by itself, don't cork TCP segments.
sysctl -w net.ipv4.tcp_autocorking=0 >/dev/null
# Sotfirqs are doing more work, so increase input queues.
sysctl -w net.core.netdev_max_backlog=10000 >/dev/null
sysctl -w net.core.somaxconn=131072 >/dev/null
sysctl -w net.ipv4.tcp_max_syn_backlog=131072 >/dev/null
```
, so Nginx also benefits from the settings.


## Tempesta FW

Current master (commit f6946bdefc016944216e297d94e216baab84bf98, with
[the HTTP/2 performance regression](https://github.com/tempesta-tech/tempesta/issues/1415#issuecomment-641326456),
which has `about 20% worse performance than a normal Tempesta FW build`).
Configuration file:
```
listen 80;

srv_group default {
    server 127.0.0.1:9090; # apache
}
vhost default {
    proxy_pass default;
}

cache 1;
cache_fulfill * *;

http_chain {
    -> default;
}
```


## Nginx

Version 1.18.0. We use almost the same Nginx configuration file with several
well-known performance tuning options, which were
_[verified](https://natsys-lab.blogspot.com/2018/03/http-requests-proxying.html)
by the Nginx development team_:
```
user www-data;
worker_processes auto;
worker_cpu_affinity auto;
pid /run/nginx.pid;
include /etc/nginx/modules-enabled/*.conf;

events {
    worker_connections   65536;
    use epoll;
    multi_accept on;
    accept_mutex off;
}
worker_rlimit_nofile    1000000;

http {
    keepalive_timeout 600;
    keepalive_requests 10000000;
    sendfile         on;
    tcp_nopush       on;
    tcp_nodelay      on;

    open_file_cache max=1000 inactive=3600s;
    open_file_cache_valid 3600s;
    open_file_cache_min_uses 2;
    open_file_cache_errors off;

    error_log /dev/null emerg;
    access_log off;

    server {
	listen 9090 backlog=131072 deferred reuseport fastopen=4096;

        location / {
            root /var/www/html;
        }
    }
}
```

The data files:
```
# ls -l /var/www/html/
total 4
-rw-r--r-- 1 root root 600 Jun 10 15:54 index.html
```
We use the same file size of 600 bytes as F-stack uses in their
[the most impressive test](https://github.com/F-Stack/f-stack#nginx-testing-result)
against Nginx and the Linux TCP/IP stack.


## 2 CPUs

The load generation VM has 4 virtual CPUs and the SUT VM has 2 virtual CPUs.

Nginx:
```
# wrk -H 'Connection: close' -c 32768 -d 30 -t 8 http://192.168.122.100:9090/
Running 30s test @ http://192.168.122.100:9090/
  8 threads and 32768 connections
  Thread Stats   Avg      Stdev     Max   +/- Stdev
    Latency     7.58ms   44.76ms   1.96s    98.81%
    Req/Sec     4.40k     3.99k   17.17k    69.49%
  1024477 requests in 30.09s, 813.86MB read
  Socket errors: connect 31755, read 0, write 0, timeout 257
Requests/sec:  34048.14
Transfer/sec:     27.05MB
```

Tempesta FW:
```
# wrk -H 'Connection: close' -c 32768 -d 30 -t 8 http://192.168.122.100:80/
Running 30s test @ http://192.168.122.100:80/
  8 threads and 32768 connections
  Thread Stats   Avg      Stdev     Max   +/- Stdev
    Latency     4.44ms   14.78ms 429.96ms   98.96%
    Req/Sec     9.38k    10.23k   39.72k    77.47%
  1895876 requests in 30.08s, 1.57GB read
  Socket errors: connect 31755, read 0, write 0, timeout 0
Requests/sec:  63020.10
Transfer/sec:     53.55MB
```

**Resume: Tempesta FW scales about 2 times better than Nginx on 2 CPUs,
even having a bug of 20% performance regression.**


## Test 4 CPUs

Let's use 4 CPUs for the SUT to check whether the Linux TCP/IP stack and Nginx
can scale and disprove the [F5](https://www.youtube.com/watch?v=d0vPUwJT1mw) and
[F-Stack](https://github.com/F-Stack/f-stack#nginx-testing-result) claims about
the Linux kernel issues.

The results for Nginx are:
```
 wrk -H 'Connection: close' -c 4096 -d 30 -t 8 http://192.168.122.100:9090/
Running 30s test @ http://192.168.122.100:9090/
  8 threads and 4096 connections
  Thread Stats   Avg      Stdev     Max   +/- Stdev
    Latency    27.15ms   79.86ms   1.85s    92.03%
    Req/Sec     8.00k     2.35k   18.03k    70.94%
  1907212 requests in 30.08s, 1.48GB read
  Socket errors: connect 0, read 0, write 0, timeout 433
Requests/sec:  63409.50
Transfer/sec:     50.37MB
```

While that the load generator and the SUT have the same CPU power, so `wrk` can't
produce enough load. I beleive vanilla Nginx/Linux can show higher results.

**Resume: Nginx and the Linux TCP/IP stack do scale from 2 CPUs to 4 CPUs, almost
linearly.**

_TODO measure performance for Tempesta FW on 4 cores, probably using an external
server or mTCP ab._


# Hardware-to-VM

In this test case we run `wrk` on a separate server. Nginx and Tempesta FW are
listening on separate sockets inside a VM on the first server.
```
    +-----------------------+      +--------------+
    |    [Server 1]     NIC |      |  [Server 2]  |
    | +--------------+   +--* <=== * NIC          |
    | |    [VM]      |   m  |      |              |
    | |              |   a  |      |      wrk     |
    | |   Nginx -----*-- c  |      +--------------+
    | |     ^        |   v  |
    | |     |        |   t  |
    | | Tempesta FW -*-- a  |
    | +--------------+   p  |
    +-----------------------+
```
Macvtap virtual interface is used to attach the VM to the server NIC directly.
We configure number of the interface queues equal to the virtual CPUs in each
test:
```XML
    <interface type='direct'>
      <mac address='52:54:00:07:88:51'/>
      <source dev='eth2' mode='private'/>
      <model type='virtio'/>
      <driver name='vhost' queues='4'/>
      <address type='pci' domain='0x0000' bus='0x00' slot='0x02' function='0x0'/>
    </interface>
```

Ping time from the server 2 to the VM (we used small network load instead of
disabling C-states):
```
# ping -qc 5 172.16.0.200
PING 172.16.0.200 (172.16.0.200) 56(84) bytes of data.

--- 172.16.0.200 ping statistics ---
5 packets transmitted, 5 received, 0% packet loss, time 3998ms
rtt min/avg/max/mdev = 0.043/0.060/0.068/0.012 ms
```
Network throughtput:
```
# iperf3 -c 172.16.0.200 -p 5000
Connecting to host 172.16.0.200, port 5000
[  4] local 172.16.0.101 port 46758 connected to 172.16.0.200 port 5000
[ ID] Interval           Transfer     Bandwidth       Retr  Cwnd
[  4]   0.00-1.00   sec  1.06 GBytes  9.14 Gbits/sec   20    684 KBytes       
[  4]   1.00-2.00   sec  1.09 GBytes  9.32 Gbits/sec    0    686 KBytes       
[  4]   2.00-3.00   sec  1.09 GBytes  9.35 Gbits/sec    0    686 KBytes       
[  4]   3.00-4.00   sec  1.09 GBytes  9.33 Gbits/sec    0    687 KBytes       
[  4]   4.00-5.00   sec  1.09 GBytes  9.36 Gbits/sec    0    689 KBytes       
[  4]   5.00-6.00   sec  1.09 GBytes  9.37 Gbits/sec    0    689 KBytes       
[  4]   6.00-7.00   sec  1.09 GBytes  9.36 Gbits/sec    0    724 KBytes       
[  4]   7.00-8.00   sec  1.09 GBytes  9.36 Gbits/sec    0    752 KBytes       
[  4]   8.00-9.00   sec  1.09 GBytes  9.34 Gbits/sec    0    764 KBytes       
[  4]   9.00-10.00  sec  1.09 GBytes  9.34 Gbits/sec    0    773 KBytes       
- - - - - - - - - - - - - - - - - - - - - - - - -
[ ID] Interval           Transfer     Bandwidth       Retr
[  4]   0.00-10.00  sec  10.9 GBytes  9.33 Gbits/sec   20             sender
[  4]   0.00-10.00  sec  10.9 GBytes  9.33 Gbits/sec                  receiver
```

_TODO plot a results table and a graph for 1 CPU, 2 CPUs and 4 CPUs SUT tests._

We used the same server to host the SUT VM, as in the previous test, and
follwing server to generate workload with `wrk`:

* [Intel Xeon CPU E3-1240v5](https://ark.intel.com/content/www/us/en/ark/products/88176/intel-xeon-processor-e3-1240-v5-8m-cache-3-50-ghz.html) (4 cores, 8 hyperthreads)
* 32GB RAM
* Mellanox ConnectX-2 Ethernet 10Gbps network adapter
* Ubuntu 16.04.6 LTS (Linux 4.4.0-97-generic)

The same `sysctl` for the load generator and a SUT are used as in the previous
VM-to-VM test.

## 1 CPU VM
## 2 CPU VM
## 4 CPU VM
Nginx:
```
# wrk --latency -H 'Connection: close' -c 16384 -d 30 -t 16 http://172.16.0.200:9090/
Running 30s test @ http://172.16.0.200:9090/
  16 threads and 16384 connections
^C  Thread Stats   Avg      Stdev     Max   +/- Stdev
    Latency    33.59ms  101.61ms   1.92s    91.52%
    Req/Sec     5.18k     1.71k   11.37k    62.63%
  Latency Distribution
     50%    6.82ms
     75%   14.34ms
     90%   23.79ms
     99%  490.17ms
  1374094 requests in 16.71s, 1.07GB read
  Socket errors: connect 0, read 0, write 0, timeout 317
Requests/sec:  82227.96
Transfer/sec:     65.32MB
```

Tempesta FW:
```
wrk --latency -H 'Connection: close' -c 16384 -d 30 -t 16 http://172.16.0.200/
Running 30s test @ http://172.16.0.200/
  16 threads and 16384 connections
  Thread Stats   Avg      Stdev     Max   +/- Stdev
    Latency    27.60ms   88.15ms   1.82s    90.86%
    Req/Sec     7.07k     1.16k   22.23k    73.76%
  Latency Distribution
     50%    3.59ms
     75%    5.45ms
     90%   11.89ms
     99%  411.26ms
  3378447 requests in 30.10s, 2.81GB read
  Socket errors: connect 0, read 47, write 0, timeout 72
Requests/sec: 112244.48
Transfer/sec:     95.48MB
```

And here we reach the KVM interruptions bottleneck. Since our hardware doesn't
support `vAPIC` we had to stop our tests. `perf kvm stat report` is
```
             VM-EXIT    Samples  Samples%     Time%    Min Time    Max Time         Avg time

  EXTERNAL_INTERRUPT    5073570    75.37%     2.02%      0.22us   3066.52us      0.96us ( +-   0.49% )
       EPT_MISCONFIG    1029496    15.29%     1.78%      0.34us   1795.92us      4.19us ( +-   0.35% )
           MSR_WRITE     279208     4.15%     0.16%      0.28us   5695.07us      1.36us ( +-   2.52% )
                 HLT     194422     2.89%    95.74%      0.30us 1504068.39us   1192.90us ( +-   4.03% )
   PENDING_INTERRUPT      89818     1.33%     0.03%      0.32us    189.53us      0.70us ( +-   0.83% )
   PAUSE_INSTRUCTION      40905     0.61%     0.26%      0.26us   1390.91us     15.39us ( +-   1.82% )
    PREEMPTION_TIMER      17384     0.26%     0.01%      0.44us    183.21us      1.49us ( +-   1.47% )
      IO_INSTRUCTION       5482     0.08%     0.01%      1.75us    186.08us      3.26us ( +-   1.19% )
               CPUID        972     0.01%     0.00%      0.30us      5.29us      0.66us ( +-   1.94% )
            MSR_READ        104     0.00%     0.00%      0.49us      2.54us      0.94us ( +-   3.29% )
       EXCEPTION_NMI          6     0.00%     0.00%      0.37us      0.78us      0.59us ( +-   9.68% )
```
