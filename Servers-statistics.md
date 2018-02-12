A file with statistics per each backend server is created in `/proc/tempesta/servers/` directory.
This file can be seen as follows:
```
# cat /proc/tempesta/servers/192.168.10.230\:8080 
Minimal response time           : 0ms
Average response time           : 4ms
Median  response time           : 3ms
Maximum response time           : 66ms
Percentiles
50%:    3ms
75%:    7ms
90%:    11ms
95%:    15ms
99%:    29ms
Total pinned sessions           : 0
Total schedulable connections   : 3
HTTP health monitor is enabled  : 1
HTTP availability       : 1
        Time until next health checking : 10
        HTTP '404' codes        : 30
        HTTP '500' codes        : 0
        HTTP '502' codes        : 0
Maximum forwarding queue size   : 1000
        Connection 000 queue size       : 0
        Connection 001 queue size       : 0
        Connection 002 queue size       : 0

```
First ten lines of the file display APM stats. The Application Performance Monitoring statistics show the time it takes to receive a complete HTTP response to a complete HTTP request. It's measured from the time Tempesta forwards an HTTP request to a back end server, and until the time it receives an HTTP response to the request (the turnaround time). The times are taken per each back end server. Minimum, maximum, median, and average times are measured, as well as 50th, 75th, 90th, 95th, and 99th
percentiles.

Next two lines show number of pinned sessions and total schedulable connections count for current server.  

Next line display server's health monitor. Value `0` means that health monitoring is disabled. If health monitoring is enabled for current server (value `1`) then next several lines are displayed with more detailed health information:
* HTTP availability of server (`1` - available, `0` - not available).
* Time in seconds until next monitoring request will be sent to server.
* Lines for each tracked HTTP status with number of accumulated responses for a certain period.  
For more information refer to 
[health monitor page](https://github.com/tempesta-tech/tempesta/wiki/Health-monitor).  

And last lines display maximum size of forwarding queue with current size for each server connection.