# UniFi Watch

UniFi Watch tells your system which internet connection your UniFi gateway is using and whether your UniFi equipment is online, so it can alert you.

## First time

1. Sign in at unifi.ui.com.
2. Go to **Settings**, then **API Keys**, and press **Create New API Key**.
3. Set **Expiration** to **Never Expires**. Check **Site Manager** only; leave **UniFi Applications** unchecked, so the key is read-only.
4. Copy the key (it is shown only once), paste it in **api_key** on the Configuration page and press Save.

It works from anywhere, so the UniFi system does not have to be on the same network.

## Speeds (optional)

The plugin can also show the last speed test of each internet connection. This needs two more settings, and your system must be able to reach the UniFi console on the local network.

1. **unifi_address**: the local IP address of your UniFi console (add `:port` if you use a pass-through).
2. **unifi_local_key**: a key made on the console itself, in **UniFi Network**, **Integrations**, **Create New API Key**.

A local key has the same rights as the account that creates it, so it can change settings unless that account cannot. UniFi has no official read-only key. Users have reported this workaround: create the key from a separate admin account, then set that account to View Only. It is not a UniFi feature and an update could change it. This plugin only reads.

Speeds are the ones UniFi saved. A connection shows **Never** until UniFi has run a speed test on it.

## Nodes

- **UniFi Internet**: **Active Connection** (Primary, Secondary, Backup or No Internet), **Devices Offline**
- One node for each internet connection, named by its failover order and provider: **ACTIVE**, **Standby** or **Down**, with **Download**, **Upload**, **Last Speed Test**, **Latency**, **Packet Loss**, **Uptime**, and the last 24 hours' **24h Checks** (out of up to 288, one every 5 minutes), **24h Avg Loss** and **24h Outages** (periods UniFi marked less than 100% up)
- One node for each UniFi device: **Online** or **Offline**, and **Firmware**

Rename any node as you like; the name is kept.

The UniFi Watch controller also has a **Restart Plugin** button. It restarts this plugin only, and a program can press it.

## Program examples

- **Failover alert:** If UniFi Internet Active Connection is not Primary. Then: send a notification.
- **Back to normal:** If UniFi Internet Active Connection is Primary. Then: send a notification.
- **Equipment down:** If UniFi Internet Devices Offline is more than 0, wait 5 minutes. Then: send a notification.
- **Daily line report:** read each connection's 24h Checks, 24h Avg Loss and 24h Outages once a day and send a notification with the numbers.

## What the alerts tell you

Turn on phone_alerts (UD Mobile) and/or alexa_alerts (spoken), below. You get a message when the internet moves off your primary line or goes down, when one internet line goes down, when a UniFi device goes offline (it names the device), and when a UniFi device has a firmware update waiting. Most also say when it is OK again. To leave one kind out, add alert_skip with these names, separated by commas: internet, line, devices offline, firmware.

## Daily line report

To get one message each day with the last 24 hours of every internet line (checks, average loss and outages), add the setting **report_time** with a time such as `7:00 AM` or `07:00`, and press Save. It goes to UD Mobile if phone_alerts is yes and is spoken if alexa_alerts is yes. Optional: **report_group** sends it to a different UD Mobile group than alert_group. To try it now, press **Send Test Alert** on the controller node; it sends the report too. If the plugin was not running at that time, the report waits for the next day.

## Phone alerts

Phone alerts are off until you turn them on. To get a UD Mobile alert when the internet moves off your primary line or goes down, or UniFi equipment goes offline, add the setting **phone_alerts** = yes on the Configuration page. You also get one when it is OK again. You need the UD Mobile app with notifications on; there is no key to enter. To alert one UD Mobile group only, add **alert_group** with the group's name as UD Mobile shows it. To leave some alerts out, add alert_skip with their names, separated by commas (internet, devices offline). To try it, reload the eisy page and press **Send Test Alert** on the UniFi Watch controller node. Values are checked once a minute, starting a few minutes after the plugin starts. You can also add alert_message to use your own wording ({what} marks what happened), and alert_groups (Name=group) to send certain nodes to their own group.

### Phone alerts, step by step

1. On your phone, install the UD Mobile app, sign in to this eisy and allow notifications.
2. Open the UniFi Watch Configuration page, add the setting **phone_alerts** with the value **yes**, and press Save.
3. Optional: to alert one UD Mobile group only, add **alert_group** with the group name exactly as UD Mobile shows it.
4. Reload the eisy page, open the UniFi Watch controller node and press **Send Test Alert**. Your phone gets a test alert.

Plugin page: https://github.com/macjeff/unifi-watch-eisy
Alexa Devices plugin (needed for spoken alerts): https://github.com/macjeff/alexa-devices-eisy

## Alexa spoken alerts

UniFi Watch can also say its alerts out loud on your Amazon Echo. This needs the **Alexa Devices** plugin by macjeff, version 2.1 or newer, from the eisy plugin store. Instructions and details: https://github.com/macjeff/alexa-devices-eisy

Spoken alerts are off until you turn them on. No Amazon skill, extra key or program is needed.

### Step 1: set up Alexa Devices (once for all your plugins)

Skip this if Alexa Devices already works on your eisy.

1. In the eisy plugin store, install **Alexa Devices**.
2. In your Amazon account, turn on 2-step verification with an authenticator app. Text message codes do not work.
3. Open the Alexa Devices Configuration page and enter your Amazon **email** and **password**.
4. Wait for a new code in the authenticator app, type the 6 digits in **code** within about 30 seconds, press Save, and restart Alexa Devices once.
5. Wait about 2 minutes until your Echo devices show as nodes. Do not restart again while it says Signing in.

### Step 2: turn on spoken alerts in UniFi Watch

1. Open the UniFi Watch Configuration page.
2. Add the setting **alexa_alerts** with the value **yes**.
3. Press Save. No restart is needed.
4. Reload the eisy page, open the UniFi Watch controller node and press **Send Test Alert**. Your Echo says: UniFi Watch. Test alert. Spoken alerts are working.

Alexa speaks the same things as the phone alerts described above. The phone alerts do not have to be on. New problems are checked once a minute, starting a few minutes after the plugin starts.

### Optional settings

- **alexa_device**: which Echo or speaker group speaks. Leave it empty or 0 for All Devices. To find the number of another one: on the Alexa Devices Announcements node use Set Target to pick it, then open http://YOUR-EISY-ADDRESS/rest/nodes/NODE-ADDRESS in a web browser (NODE-ADDRESS is the address shown for that node in the Nodes list, such as n057_say) and sign in with your eisy login. On the line that names your Echo or group, the number after value= is what to type. Do not count places in the list, because numbers can be skipped. Speaker groups work too, so one group can reach many Echos.
- **alexa_message**: your own wording, with {what} where the alert goes, for example: Heads up. {what}
- Start alexa_message with [announce] to get the announcement chime, or with [device 3] to use Echo number 3.
- **alert_skip** leaves alerts out of speech too.
- They can be spoken at any hour, including at night.

### If you hear nothing

- Check that alexa_alerts is yes and that you pressed Save.
- Check that Alexa Devices is running, signed in and version 2.1 or newer.
- Check the alexa_device number, or set it to 0.
- A request that Alexa Devices does not pick up within 2 minutes is dropped, so nothing is said late. The log of this plugin notes it the next time it speaks.

## Things to know

- Latency, packet loss, uptime and the 24h numbers come from UniFi's reports and can be an hour or more old.
- Route (traceroute) changes are not available: UniFi's cloud API reports latency/loss/uptime per connection, not the path packets take.
- Live traffic and switch port details are not shown.
- One UniFi console per installation.

## Privacy

The plugin talks to api.ui.com and, only if you set it, your own console's local address. It only reads. The console's own certificate is not checked on the local connection.

UniFi is a trademark of Ubiquiti Inc. This plugin is not made or approved by Ubiquiti.

## Plugin notices

The messages this plugin shows on its own page about a problem (a failed sign-in, a lost connection and the like) can also alert you. Each is a separate setting, off until you add it: add a custom parameter named `Alert on plugin problem to UD Mobile` with the value `yes`, and/or one named `Alert on plugin problem to Alexa` with the value `yes`, then Save. Optional: `notice_group` sends the UD Mobile ones to another group than `alert_group`. Each problem is sent once, when it first appears. Alexa speaks on the Echo or speaker group set in `alexa_device` (empty or 0 is All Devices) and needs the Alexa Devices plugin.
