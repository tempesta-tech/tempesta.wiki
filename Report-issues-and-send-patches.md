## Report an incident

Preferred way to report incident is to use 
[the issues pane on project's Github page](https://github.com/tempesta-tech/tempesta/issues).

Please, add as much as possible information about incident:
* Issue description, e.g. crash, freeze or unexpected behaviour;
* Steps to reproduce the issue;
* Linux Kernel and Tempesta FW versions. If built from sources tree-ish (SHA-1)
  is required. If install from packages, Release tag is needed;
* Kernel crash information from `/var/crash/%Date%` directory:  `dmesg` and
  `dump` files. For issues happen on custom kernels information about
  patches applied to the kernel, kernel configuration, kernel image and debug
  symbols may be very helpful;
* Contact e-mail for faster cooperation.


## Send patches

Patches are welcomed through
[Pull requests on the project page](https://github.com/tempesta-tech/tempesta/pulls).
Refer to Github user guide for
[pull request manual](https://help.github.com/articles/creating-a-pull-request-from-a-fork/).
