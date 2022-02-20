Clouds use virtualization technologies in their operation. [Tempesta FW](https://github.com/tempesta-tech/tempesta) can work
in a virtualized environment, so it can be used in clouds. Since [Tempesta FW](https://github.com/tempesta-tech/tempesta)
extends Linux operating system, it's sensitive to type of the virtualization
environment. The doc describes [Tempesta FW](https://github.com/tempesta-tech/tempesta) use cases in different virtual
environments.


# Hardware virtualization

Examples of hardware virtualization are
[KVM](https://www.linux-kvm.org/page/Main_Page) and Xen in HVM mode.
[Amazon EC2](https://aws.amazon.com/ec2/) uses
this type of virtualization for
[HVM AMIs](http://docs.aws.amazon.com/AWSEC2/latest/UserGuide/virtualization_types.html).
A guest operating system isn't aware about vertualized environment, so the case
is the most straightforward to deploy and use.
In fact [QEMU](http://www.qemu-project.org/) is the most used virtualization by
our development team.
We also have tested [Tempesta FW](https://github.com/tempesta-tech/tempesta) usage at Amazon EC2 M4 instance.
Since guest OS kernel is totally isolated from the host, hardware virtualization
provides the most reliability and security at the cost of performance however.

## Private cloud

[Tempesta FW](https://github.com/tempesta-tech/tempesta) can be deployed in either a private cloud or a public cloud using
hardware virtualization. In private cloud you can deploy [Tempesta FW](https://github.com/tempesta-tech/tempesta) at the host
system, so that it will accelerate and protect Web applications running in VMs.

![](prvt_cloud.png)

## Public cloud

If a public cloud uses KVM, then you can deploy [Tempesta FW](https://github.com/tempesta-tech/tempesta) in a VM to serve
Web services in other VMs. Note that you still can use common HTTP server (e.g.
Apache HTTPD) in the same VM with [Tempesta FW](https://github.com/tempesta-tech/tempesta). You can use the same deployment
scenario in private cloud as well.

![](pub_cloud.png)

*Note:* [Tempesta FW](https://github.com/tempesta-tech/tempesta) [requires](https://github.com/tempesta-tech/tempesta#prerequisites)
SSE 4.2 and AVX2, so ensure that the public cloud instance is running on top of
appropriate hardware. Amazon EC2 uses different hardware depending on an
instance type, the instance types and their hardware can be found
[here](https://aws.amazon.com/ec2/instance-types/).


## Migration

A KVM virtual machine with running [Tempesta FW](https://github.com/tempesta-tech/tempesta) can be migrated to other host
system. Live migration can be used to minimize the downtime.
See [KVM migration page](https://www.linux-kvm.org/page/Migration) for more
information.


# Paravirtualization

Probably the most famous example of paravirtualization is
[Xen](https://xenproject.org/). Whie the most
[Amazon EC2](https://aws.amazon.com/ec2/) instances are HVMs, there are still
several paravirtualization instances,
[PV AMIs](http://docs.aws.amazon.com/AWSEC2/latest/UserGuide/virtualization_types.html).

Technically you can use [Tempesta FW](https://github.com/tempesta-tech/tempesta) in paravirtualized environment, either at
domU or dom0 layer in terms of Xen, just the same way as for hardware
virtualization case.
However, [Paravirtualization](https://en.wikipedia.org/wiki/Paravirtualization)
requires OS kernel awareness about running in paravirtualized environment,
so you need to build your Linux kernel with configured paravirtualization.

## Amazon EC2 PV AMI

To run [Tempesta FW](https://github.com/tempesta-tech/tempesta) in Amazon EC2 PV instance, you need
[to build Tempesta FW's kernel](https://github.com/tempesta-tech/tempesta#build)
according to
[Xen's kernel config](https://wiki.xenproject.org/wiki/Mainline_Linux_Kernel_Configs).
Please use following
[guide](docs.aws.amazon.com/AWSEC2/latest/UserGuide/UserProvidedKernels.html#Paravirtual_instances)
to load the Xen guest kernel with [Tempesta FW](https://github.com/tempesta-tech/tempesta) support in Amazon EC2 PV AMI.


# Containers

The popular examples of container virtualization are
[LXC (Linux Containers)](https://linuxcontainers.org/),
[OpenVZ](https://openvz.org/) and its commercial variant
[Virtuozzo](https://virtuozzo.com/).

All guest containers and the host system share the same Linux kernel,
so [Tempesta FW](https://github.com/tempesta-tech/tempesta) must be installed on the host system. In this case [Tempesta FW](https://github.com/tempesta-tech/tempesta)
can proxy ingress traffic to hosted containers, just like
[the private cloud case](Clouds#private-cloud).


# Kubernetes Ingress

While [Tempesta FW](https://github.com/tempesta-tech/tempesta) can not work inside a container, it can be used as an edge
router for
[Kubernetes Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)
either being installed on the host system servicing the pods or on a separate
node.

At the moment we don't have an
[ingress controller](https://kubernetes.io/docs/concepts/services-networking/ingress-controllers/)
for [Tempesta FW](https://github.com/tempesta-tech/tempesta). If you need one, then please
[fill an issue](https://github.com/tempesta-tech/tempesta/issues/new/choose)
so that we can take it into the development scope.
