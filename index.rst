
Home
====

|image0|

`Tempesta FW <https://github.com/tempesta-tech/tempesta>`__ is an
open-source application delivery controller (ADC) built into Linux that
provides fast web content acceleration and web application protection.
It is built into the Linux TCP/IP stack for better and more stable
performance relative to usual modern HTTP accelerators and load
balancers. Not only that, but it provides the same user experience as
normal Linux installations, meaning that it can be installed on almost
any server and is easier to use than hardware appliances.

Design considerations
---------------------

`Tempesta FW <https://github.com/tempesta-tech/tempesta>`__ is designed
with following considerations which define its architecture:

1. `Tempesta FW <https://github.com/tempesta-tech/tempesta>`__ targets
   maximum performance in modern Linux/x86-64 environments. Thus, it
   frequently migrates to new Linux kernels and requires relatively
   modern hardware.

2. Modern hardware has plenty of RAM. This consideration eliminates
   requirement of slow disks access making `Tempesta
   FW <https://github.com/tempesta-tech/tempesta>`__ working with RAM
   only. The web cache is very fast, but doesn't suite to handle volumes
   of large content. If you need to cache data larger than your RAM,
   then use other web accelerators behind `Tempesta
   FW <https://github.com/tempesta-tech/tempesta>`__: the whole
   installation benefits from small and fast cache at first layer.

3. `Tempesta FW <https://github.com/tempesta-tech/tempesta>`__ is fully
   Linux compatible. All the existing Linux software works with
   `Tempesta FW <https://github.com/tempesta-tech/tempesta>`__. It
   significantly different from kernel bypass approaches (e.g. DPDK or
   Netmap): web accelerator built on top of the technologies don't allow
   you to use such handy tools with your network traffic as Netfilter,
   Tcpdump, Tc and so on. (Actually, in some cases you can use the
   tools, but copying through dummy network interfaces is required
   making the whole system slower).

The best description of `Tempesta
FW <https://github.com/tempesta-tech/tempesta>`__ design and
architecture can be found in our talk on Netdev 2.1 referenced at the
below.

Demo
----

`Tempesta FW <https://github.com/tempesta-tech/tempesta>`__ has appeared
in the Security Weekly show (issue PSW #669): `Fast And Secure
Web <https://securityweekly.com/shows/fast-and-secure-web-alexander-krizhanovsky-psw-669/>`__.
In the show we has discussed the typical use cases for `Tempesta
FW <https://github.com/tempesta-tech/tempesta>`__ as well as showed the
**demo**.

Publications
------------

1. `Kernel HTTP/TCP/IP stack for HTTP DDoS
   mitigation <https://www.netdevconf.org/2.1/session.html?krizhanovsky>`__,
   Netdev 2.1, April 2017.
   `Video <https://www.youtube.com/watch?v=3oHMFgUY1iY>`__.

2. `Tempesta FW: Linux Application Delivery
   Controller <https://archive.fosdem.org/2017/schedule/event/tempesta/>`__,
   FOSDEM'17, February 2017.
   `Video <https://www.youtube.com/watch?v=EygwuD2SWZ0>`__.

3. `Tempesta FW, a handfull firewall against DDoS
   attacks <https://hackmag.com/uncategorized/tempesta-fw-ddos/>`__,
   HackMag, 2015.

.. |image0| image:: tempesta_technologies_logo_small.png

.. Hidden TOCs

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Home

   About <Home.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Requirements

   Requirements <Requirements.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Installation

   Methods <Installation.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Run-&-Stop

   Run-&-Stop <Run-&-Stop.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Configuration

   Getting started <Configuration.md>
   On-the-fly-Reconfiguration <On-the-fly-Reconfiguration.md>
   Handling clients <Handling-clients.md>
   Backend servers <Backend-servers.md>
   Load Balancing  <Scheduling-and-Load-Balancing.md>
   Caching Responses <Caching-Responses.md>
   Non-Idempotent Requests <Non-Idempotent-Requests.md>
   Modify HTTP Messages <Modify-HTTP-Messages.md>
   Virtual hosts and locations <Virtual-hosts-and-locations.md>
   HTTP Session Management <Sticky-Cookie.md>
   HTTP Tables <HTTP-tables.md>
   HTTP(S) Security <HTTP-security.md>
   Header Via <Header-Via.md>
   Health monitor <Health-monitor.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Tempesta TLS

   Tempesta TLS <Tempesta-TLS.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Best practices

   Managing servers behind Tempesta FW <Managing-servers-behind-tempesta.md>
   Virtual host confusion <Vhost-Confusion.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Migration

   Migration from Nginx <Migration-Nginx.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Application Performance Monitoring

   Application Performance Monitoring <Application Performance Monitoring.md>
   Performance statistics <Performance-statistics.md>
   Servers statistics <Servers-statistics.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Use Cases

   Use cases <Use-cases.md>
   Clouds <Clouds.md>
   High availability <High-availability.md>
   DDoS mitigation <DDoS-mitigation.md>
   Web security <Web-security.md>
   WAF acceleration <WAF-acceleration.md>
   Best practices <Best-practices.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Performance

   Performance <Performance.md>
   Virtualization <Hardware-virtualization-performance.md>
   HTTP cache <HTTP-cache-performance.md>
   HTTP transactions <HTTP-transactions-performance.md>
   HTTPS <HTTPS-performance.md>

.. toctree::
   :maxdepth: 2
   :hidden:
   :caption: Contributing

   Report issues and send patches <Report-issues-and-send-patches.md>
   Development guidelines <Development-Guidelines.md>
   Debugging and troubleshooting <Debugging-and-troubleshooting.md>
   Prepare a new release <Prepare-a-new-release.md>
   Testing <Testing.md>
   QTCreator project <QTCreator-project.md>



