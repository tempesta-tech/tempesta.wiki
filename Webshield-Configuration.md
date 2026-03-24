# Operation Modes

WebShield can learn your normal traffic in `historical` or `real` modes or just use
predefined thresholds in no training mode.

```bash
TRAINING_MODE="off"
```

In this mode standard deviation and mean are determined using sliding window with
time offset and duration as
`[-BLOCKING_WINDOW_DURATION_SEC * 3, -BLOCKING_WINDOW_DURATION_SEC *2]`.
This way is flexible and doesn't require static parameters, but immediate spikes are caught.

## Historical Mode

The WebShield can be configured to start in historical mode. In this mode the script learns form the historical 
data stored and retrieved from ClickHouse. To enable it, set the following in your app configuration:

```bash
TRAINING_MODE="historical"
```

You can also configure the `TRAINING_MODE_DURATION_MIN` variable, which defines how far back (in minutes) the script 
should look to analyze user traffic. If the calculated values are too low, the script will prefer 
to use the default thresholds from the configuration.

This mode is especially useful when the actual average system load is unknown, and it's more effective to 
let the WebShield determine reasonable thresholds automatically.

## Real Mode

In cases where historical data is not available, but you still want to automatically set thresholds,
you can start the WebShield with:

```bash
TRAINING_MODE="real"
```

This mode works similarly to historical, with one key difference:
the script waits for a specified amount of time to collect fresh data, and only then begins analysis.

To train the script using the last 10 minutes of live traffic, you can use:

```bash
TRAINING_MODE_DURATION_MIN=10
```

During this period, the WebShield will gather user activity, calculate average metrics,
apply multipliers (as in historical mode), and set the thresholds accordingly.

# Persistent Users

This feature is available only in `historical` and `real` modes, as it requires existing traffic data for analysis.

WebShield reacts on system metrics getting worse and kills the most aggressive clients impacting to the system overload. 
However, it might false positively kill benign clients who have been working with the system before the degradation event. 
The set of such persistent clients can also be learnt by WebShield.

The WebShield can identify persistent users — users that generate regular, consistent traffic — and protect them during an attack.
All users except those marked as persistent can potentially be blocked.

This feature is available in both `historical` and `real` modes.

To configure persistent user detection, use the following variables:

```bash
PERSISTENT_USERS_ALLOW=True
PERSISTENT_USERS_WINDOW_OFFSET_MIN=60
PERSISTENT_USERS_WINDOW_DURATION_MIN=60
```

# Known User-Agent Values

Another way to protect trusted users during a DDoS attack is by maintaining a list of known User-Agents.
You can define these in a separate configuration file.

By default, the path to this file is:

```bash
/etc/tempesta/webshield/allow_user_agents.txt
```

An example configuration might look like:

```log
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.6367.91 Safari/537.36
Mozilla/5.0 (X11; Linux x86_64; rv:127.0) Gecko/20100101 Firefox/127.0
```

Each User-Agent should be on a separate line.

If you want to use a custom location for this file, you can set the following variable in your config:

```bash
ALLOWED_USER_AGENTS_FILE_PATH=/your/custom/path.txt
```

Requests with matching User-Agents will be ignored by the blocking logic and treated as safe.
This is quite unreliable way to whitelist client since many, even relatively simple, DDoS attacks use a pool of real 
life user agents. In practice this is the most useful for Web API if your clients use some specific User-Agent values. 
This still won't help if an attacker prepares an attack specifically for your service, but it'd safe to say that 90% or 
more DDoS attacks aren't prepared for a specific target.

# Whitelisted Bots

There are many different bots that generate legitimate traffic. These include Google crawlers, Facebook crawlers, various security bots, and others. Blocking some of them may have negative effects on Search Engine Optimization (SEO) and other processes.

Webshield supports a whitelist of Google bots. It is enabled by default.

```bash
BOTS_WHITE_LIST_ALLOWED=["google"]
```

You can also define your own bots and use them in Webshield. Here is an example of such an external module. Let’s create the file `/etc/tempesta/shield/custom_bot_whitelist.py`:

```python
import ipaddress

class MyCustomIPWhitelist:
    name = 'external'

    def __init__(self, logger): 
        ...

    async def get_list(self) -> list[ipaddress.IPv4Network | ipaddress.IPv4Network]:
        return [ipaddress.IPv4Network('127.0.0.1/32')]

def get_class_list() -> list: 
    return [TestClass]
```

Here are some important points: you should define the global method `get_class_list`, which does not accept any arguments but returns a list of classes that describe parsers. Each class should have a class-level attribute `name` and a coroutine `get_list` that returns a list of IP networks.

Then you need to add this file to the config and enable your whitelist by name:

```bash
BOTS_WHITE_LIST_ALLOWED=["external"]
BOTS_WHITE_LIST_EXTERNAL_SOURCES=["/etc/tempesta/shield/custom_bot_whitelist.py"]
```

# Blocking Methods

The WebShield supports several methods for blocking users:

| NAME | DESCRIPTION                                |
|-|--------------------------------------------|
| tft | Client TLS connection fingerprint          |
| tfh | Client HTTP fingerprint                    |
| ipset | Block by  ip using ipset + iptables |
| nftables | Block by ip using nftables |

By default, the tft blocking method is used. However, multiple methods can be specified, including combinations:

```bash
BLOCKING_TYPES=["tft", "ipset"]
```

# Unblocking Users

After a DDoS attack, blocked users can be automatically unblocked.
The default blocking duration is controlled by the `BLOCKING_TIME_MIN` variable (in minutes).

Once the specified time has passed, the WebShield will check blocked users periodically
and remove their blocks if the time limit has been exceeded.

You can configure how often this check is performed using:

```bash
BLOCKING_RELEASE_TIME_MIN=5
```

This ensures that users are not blocked longer than necessary, while still maintaining protection during an active attack.
