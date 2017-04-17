Debian 9 Stretch is the only officially supported Linux distribution for the 
moment. Prebuilt packages are available for both patched kernel and TempestaFW.
Kernel package is build with patches from Debian maintainers and kernel
configuration.

# Install patched Kernel

Download Debian packages from
[the patched kernel repository releases page](https://github.com/tempesta-tech/linux-4.8.15-tfw/releases).
Release page contains all packages built from `linux` source package. But the
minimum set of packages to run TempestaFW is relatively small:

* linux-image-4.8.0-tempesta-amd64-unsigned\_4.8.15-tfw1-1\_amd64.deb
* linux-kbuild-4.8\_4.8.15-tfw1-1\_amd64.deb
* linux-headers-4.8.0-tempesta-common\_4.8.15-tfw1-1\_amd64.deb
* linux-headers-4.8.0-tempesta-amd64\_4.8.15-tfw1-1\_amd64.deb
* linux-headers-4.8.0-tempesta-all-amd64\_4.8.15-tfw1-1\_amd64.deb
* linux-headers-4.8.0-tempesta-all\_4.8.15-tfw1-1\_amd64.deb

Simply install packages one-by-one in the same order as listed above:
```sh
dpkg -i <package-file>
```

Refer to [Install from Sources section](https://github.com/tempesta-tech/tempesta/wiki/Install-from-Sources)
to compile and install custom kernel.

# Install TempestaFW

TepmestaFW is available as a
[DKMS](https://en.wikipedia.org/wiki/Dynamic_Kernel_Module_Support) module from
[TempestaFW releases page](https://github.com/tempesta-tech/tempesta/releases).
That allow to recompile TempestaFW once kernel was updated and support both
AVX2 capable and not-capable machines with single package, but require to have
compile-time dependencies.

Since TempestaFW is implemented as in-kernel module and it is under development,
issues in it can affect stability of the kernel and may lead to a kernel
crush. As a solution `kdump` is set as dependency for TempestaFW. It allows to
save crash dump information to `/var/crash/%Date%` and reboot system after the
crash. It is highly recommended to enable `kdump` during install of 
`kdump-tools` package. `kdump` requires system reboot after installation.

Install TempestaFW package dependencies and the package itself:
```sh
apt-get install dkms libboost-dev libboost-program-options-dev kdump-tools
dpkg -i tempesta-fw-dkms*
```

Once package is installed it will be build against all supported kernels.

Package provides systemd unit files for convenient management of TempestaFW.
To start and stop TempestaFW use the next commands:
```sh
systemctl start tempesta-fw.service
systemctl stop tempesta-fw.service
```

To add or remove TempestaFW from bootup process, use:
```sh
systemctl enable tempesta-fw.service
systemctl disable tempesta-fw.service
```

Installation of a new version of TempestaFW package will not stop or reload
running TempestaFW instance. Manual restart is required.
