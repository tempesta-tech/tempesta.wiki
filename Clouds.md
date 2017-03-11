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

## Private cloud

Tempesta FW can be deployed in either a private cloud or a public cloud using
hardware virtualization. In private cloud you can deply Tempesta FW at the host
system, so that it will accelerate and protect Web applications runing in VMs.

![](prvt_cloud.png)

## Public cloud

If a public cloud uses KVM, then you can deploy Tempesta FW in a VM to serve
Web services in other VMs. Note that you still can use common HTTP server (e.g.
Apache HTTPD) in the same VM with Tempesta FW. You can use the same deployment
scenario in private cloud as well.

![](pub_cloud.png)

## Migration

A KVM virtual machine with running Tempesta FW can be migrated to other host
system. Live migration can be used to minimize the downtime.
See [KVM migration page](https://www.linux-kvm.org/page/Migration) for more
information.


# Paravirtualization


# Containers
