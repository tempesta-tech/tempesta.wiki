# Prepare to Start

TempestaFw requires the patched Linux kernel. It can be 
[built from sources](https://github.com/tempesta-tech/tempesta/wiki/Install-from-Sources) 
or [installed from binary packages](https://github.com/tempesta-tech/tempesta/wiki/Install-from-packages).
Boot to the patched kernel before running TempestaFW.

Optionally, add kernel parameter `tempesta_dbmem` to the kernel command line. 
The value is the order of 2MB memory blocks reserved on each NUMA node for 
Tempesta database. Huge pages are used if possible. The default value is 
8 which stands for 512Mb reserved on each NUMA node. Minimum value is 4 (32MB).
```
tempesta_dbmem=4
```

# Startup script

A simple startup provided with TempestaFW sources is able to load TempestaFW
kernel modules, configure network adapters for better performance and start
TempestaFW. The same script can also be to stop and reload TempestaFW.

Start and stop TempestaFW:
```
$ ${tempesta_src_dir}/scripts/tempesta.sh --start
$ ${tempesta_src_dir}/scripts/tempesta.sh --stop
```

BY default the startup script uses configuration file located at `etc/tempesta_fw.conf`
in TempestaFW sources directory. It is possible to start TempestaFW with
custom configuration file location:
```
$ TFW_CFG_PATH="/opt/tempesta.conf" ${tempesta_src_dir}/scripts/tempesta.sh --start
```

[On-the-fly reconfiguration](https://github.com/tempesta-tech/tempesta/wiki/On-the-fly-reconfiguration):
```
$ ${tempesta_src_dir}/scripts/tempesta.sh --reload
```


# Systemd service

TempestaFW [binary packages](https://github.com/tempesta-tech/tempesta/wiki/Install-from-packages)
also provide `tempesta-fw.service` systemd unit file for loading TempestaFW
on system start. Unlike manual start via the startup script the systemd
unit supports only one location of configuration file: `/etc/tempesta_fw.conf`.
The unit file is controlled in the same way like any other systemd units:

* starting and stopping:
```
$ systemctl start tempesta-fw.service
$ systemctl stop tempesta-fw.service
$ systemctl restart tempesta-fw.service
```
* run TempestaFW on system start:
```
$ systemctl enable tempesta-fw.service
$ systemctl disable tempesta-fw.service
```
* [On-the-fly reconfiguration](https://github.com/tempesta-tech/tempesta/wiki/On-the-fly-reconfiguration):
```
$ systemctl reload tempesta-fw.service
```
