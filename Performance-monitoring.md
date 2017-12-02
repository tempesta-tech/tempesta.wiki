Tempesta FW dynamically monitors upstream server performance and using machine
learning algorithms predicts how that performance will change in the near
future. [Adaptive load balancing](https://github.com/tempesta-tech/tempesta/wiki/Scheduling-and-Load-Balancing#ratio-scheduler)
leverages that data to forward client requests to the server that has, or is
expected to have, the smallest workload.

Tempesta FW measures the delays between when client requests are forwarded to
the upstream server and the server response. That data is collected and
analyzed, so system administrators can monitor online statistics for each
backend server.

* [Performance statistics](https://github.com/tempesta-tech/tempesta/wiki/Performance-statistics)
* [Servers statistics](https://github.com/tempesta-tech/tempesta/wiki/Servers-statistics)

