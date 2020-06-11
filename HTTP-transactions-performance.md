In this test a load generator establishes a new TCP connection with an HTTP
server for each HTTP request. I.e. all the HTTP requests contain header
```
Connection: close
```
The main purpose of the test is to cause significant load onto the Linux
TCP/IP stack and check how the stack and Tempesta FW scale.


## The misbeliefs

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


## Benchmarks summary

_TODO plot a results table and a graph for 1 CPU, 2 CPUs and 4 CPUs SUT tests._


## The test environment

### The server

* [Intel Xeon CPU E3-1240v5](https://ark.intel.com/content/www/us/en/ark/products/88176/intel-xeon-processor-e3-1240-v5-8m-cache-3-50-ghz.html) (4 cores, 8 hyperthreads)
* 32GB RAM
* Debian 9.12 (Linux 4.19.0-0.bpo.8-amd6)


### VMs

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

#### The load generation VM

Debian 9.12, Linux kernel 4.19.0. Only this non-standard `sysctl` was used
```
sysctl -w net.ipv4.tcp_fin_timeout=3
```
to faster release sockets between the tests. (Otherwise a test running, while
there are still many `TIME-WAIT` sockets from a previous test, stucks on
looping in `__inet_check_established()`).


#### The system under test VM

Debian 9.12, Tempesta kernel 4.14.32-tfw.

Tempesta FW's start script implies following `sysctl`'s:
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


## Test 2 CPUs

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
