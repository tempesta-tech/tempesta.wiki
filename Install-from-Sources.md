Instructions below are describes compilation from sources on Debian Bullseye
(Debian 11), which is the preferred build and execution environment for
the moment. But with a bit of changes the instructions can be applied to other
GNU/Linux distributions.


# Build requirements

* 35-40 GB of free disk space.
* At least 2GB RAM.
* GNU Make 3.82 or higher.
* GCC and G++ compilers of versions 4.8 or higher (`g++` package on Debian)
* Boost library of version 1.53 or higher (`libboost-all-dev` package on
  Debian-based systems).
* fakeroot.
```sh
apt-get install gcc g++ libboost-all-dev fakeroot
```

# Compiling the patched Kernel

## Install build dependencies

The easiest way to install all the build dependencies for the Linux kernel is
to use information from sources repository.

Make sure that the line
```sh
deb-src http://deb.debian.org/debian bullseye main
```
(or appropriate line for other Debian version)
is present in `/etc/apt/sources.list` or add it if it missing.


Then all the build dependencies can be simply installed with single command:
```sh
apt-get update
apt-get build-dep linux
```

## Obtain kernel sources

To build **release-0.6** (stable), get Linux kernel 4.14.32 with Tempesta
patches:
```sh
git clone https://github.com/tempesta-tech/linux-4.14.32-tfw
```

Or apply [the patch set](https://github.com/tempesta-tech/tempesta/blob/release-0.6/linux-4.14.32.patch)
to 4.14.32 kernel sources.

For the build of **0.7** (current), get Linux kernel 5.10.35 with Tempesta-Tech
patches:
```sh
git clone https://github.com/tempesta-tech/linux-5.10.35-tfw
```

Or apply [the patch set](https://github.com/tempesta-tech/tempesta/blob/master/linux-5.10.35.patch)
to 5.10.35 kernel sources.

## Configure Kernel

Before build Linux Kernel must be configured. Recommended way is to reuse
current kernel's configuration with TempestaFw-specific changes.

Ensure that the kernel tree is absolutely clean:
```sh
cd <path-to-tempesta-patched-kernel>
make clean && make mrproper
```

Copy current kernel's configuration:
```sh
cp /boot/config-$(uname -r) .config
```

Comment the following lines in copied `.config` file in a text editor if set to "y" before proceed. But keep in mind that it prevent using recommended way of building kernel sources with `make deb-pkg`:

* CONFIG_SYSTEM_TRUSTED_KEYRING
* CONFIG_SYSTEM_TRUSTED_KEYS

Comment also the lines if you wish `CONFIG_LSM` option set with `make olddefconfig` automatically:

* all CONFIG_DEFAULT_SECURITY_* lines
* CONFIG_LSM line 

Use default options:
```sh
make olddefconfig
```

Or update the configuration to suit the sources interactively, this will ask about the differences:
```sh
make oldconfig
```

Or 

Use a text editor to manually set all that options to "y" in `.config` file:

* CONFIG\_SLUB
* CONFIG\_SECURITY
* CONFIG\_SECURITY\_NETWORK
* CONFIG\_SECURITY\_TEMPESTA
* CONFIG\_DEFAULT\_SECURITY\_TEMPESTA
* "tempesta" listed first in CONFIG\_LSM, e.g.
```
CONFIG_LSM="tempesta,lockdown,yama,loadpin,safesetid,integrity,selinux,smack,tomoyo,apparmor,bpf"
```

For Linux kernel 5.10.35 and version **0.7** (current) the next config options should be set as well:

* CONFIG\_SOCK\_CGROUP\_DATA
  (Needs CONFIG\_NET, CONFIG\_CGROUPS and CONFIG\_CGROUP\_NET\_PRIO to be selected)

## Compile and install Kernel

The recommended way is to compile the kernel and prepare packages to be
installed via package manager:
```sh
make deb-pkg -j$(nproc)
dpkg -i ../linux-headers-* ../linux-image-*
```

Traditional way is to compile the kernel and manually install modules and
kernel image:
```sh
make -j$(nproc)
make modules_install
make install
```

# Compiling TempestaFW

## Install build dependencies

Install build dependencies by calling the next command:
```sh
apt-get install build-essential libboost-dev libboost-program-options-dev
```

## Obtain sources

Get TempestaFW from Github repository:
```sh
git clone https://github.com/tempesta-tech/tempesta
cd tempesta
```

## Compile TempestaFW

TempestaFW is out-of-tree kernel module. It is recommended to reboot into
Tempesta's patched kernel and install kernel headers before building the module.
Simply run `make` to prepare the module:
```sh
make
```

It is also possible to build the module against target kernel sources directory:
```sh
make KERNEL=<path-to-kernel>
```
