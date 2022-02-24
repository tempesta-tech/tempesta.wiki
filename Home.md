# Home
![](tempesta_technologies_logo_small.png)

[**Tempesta FW**](https://github.com/tempesta-tech/tempesta) is an open-source application delivery controller (ADC) built
into Linux that provides fast web content acceleration and web application
protection. It is built into the Linux TCP/IP stack for better and more stable
performance relative to usual modern HTTP accelerators and load balancers.
Not only that, but it provides the same user experience as normal Linux
installations, meaning that it can be installed on almost any server and is
easier to use than hardware appliances.


## Design considerations

[Tempesta FW](https://github.com/tempesta-tech/tempesta) is designed with following considerations which define its
architecture:

1. [Tempesta FW](https://github.com/tempesta-tech/tempesta) targets maximum performance in modern Linux/x86-64 environments.
   Thus, it frequently migrates to new Linux kernels and requires relatively
   modern hardware.

1. Modern hardware has plenty of RAM. This consideration eliminates requirement
   of slow disks access making [Tempesta FW](https://github.com/tempesta-tech/tempesta) working with RAM only. The web cache
   is very fast, but doesn't suite to handle volumes of large content. If you
   need to cache data larger than your RAM, then use other web accelerators
   behind [Tempesta FW](https://github.com/tempesta-tech/tempesta): the whole installation benefits from small and fast cache
   at first layer.

1. [Tempesta FW](https://github.com/tempesta-tech/tempesta) is fully Linux compatible. All the existing Linux software works
   with [Tempesta FW](https://github.com/tempesta-tech/tempesta). It significantly different from kernel bypass approaches
   (e.g. DPDK or Netmap): web accelerator built on top of the technologies
   don't allow you to use such handy tools with your network traffic as
   Netfilter, Tcpdump, Tc and so on. (Actually, in some cases you can use
   the tools, but copying through dummy network interfaces is required making
   the whole system slower).

The best description of [Tempesta FW](https://github.com/tempesta-tech/tempesta) design and architecture can be found in
our talk on Netdev 2.1 referenced at the below.


## Demo

[Tempesta FW](https://github.com/tempesta-tech/tempesta) has appeared in the Security Weekly show (issue PSW #669):
**[Fast And Secure Web](https://securityweekly.com/shows/fast-and-secure-web-alexander-krizhanovsky-psw-669/)**.
In the show we has discussed the typical use cases for [Tempesta FW](https://github.com/tempesta-tech/tempesta) as well
as showed the **demo**.


## Publications

1. [Kernel HTTP/TCP/IP stack for HTTP DDoS mitigation](https://www.netdevconf.org/2.1/session.html?krizhanovsky),
   Netdev 2.1, April 2017. **[Video](https://www.youtube.com/watch?v=3oHMFgUY1iY)**.

1. [Tempesta FW: Linux Application Delivery Controller](https://archive.fosdem.org/2017/schedule/event/tempesta/),
   FOSDEM'17, February 2017. **[Video](https://www.youtube.com/watch?v=EygwuD2SWZ0)**.

1. [Tempesta FW, a handfull firewall against DDoS attacks](https://hackmag.com/uncategorized/tempesta-fw-ddos/),
   HackMag, 2015.

