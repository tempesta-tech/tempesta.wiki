Clouds use virtualization technologies in their operation. Tempesta FW can work
in a virtualized environment, so it can be used in clouds. Since Tempesta FW
extends Linux operating system, it's sensitive to type of the virtualization
environment. The doc describes Tempesta FW use cases in different virtual
environments.

# Hardware virtualization

Examples of hardware virtualization are
[KVM](https://www.linux-kvm.org/page/Main_Page) and XEN in HVM mode. A guest
operating system isn't aware about vertualized environment, so the case is the
most straightforward to deploy and use.
In fact [QEMU](http://www.qemu-project.org/) is the most used virtualization by
our development team. Since guest OS kernel is totally isolated from the host,
hardware virtualization provides the most reliability and security at the cost
of performance however.

Tempesta FW can be deployed in either a private cloud or a public cloud using
hardware virtualization. In private cloud you can deply Tempesta FW at the host
system, so that it will accelerate and protect Web applications runing in VMs.

![](prvt_cloud.png)

# Paravirtualization

# Containers
