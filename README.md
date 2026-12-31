# UniFi Watch

**NEW:** direct UD Mobile and Alexa alerts (requires the [Alexa Devices plugin](https://github.com/macjeff/alexa-devices-eisy)).

Know the moment your internet switches to a backup line. UniFi Watch alerts your phone and Echo when your gateway fails over or the internet goes down, when a UniFi device goes offline (it names the device), when one internet line goes down, and when firmware updates are waiting, plus a daily report of each line's last 24 hours (checks, loss, outages).

- Shows which connection is active, each line's latency, packet loss and uptime.
- Direct UD Mobile alerts (no key needed) and Alexa alerts (requires the Alexa Devices plugin: https://github.com/macjeff/alexa-devices-eisy ). Both are off until you set phone_alerts = yes or alexa_alerts = yes on the Configuration page.
- Needs a read-only UniFi Site Manager API key. Speed readings need an owner key made on the gateway and your eisy on the same network. One gateway per installation.
- Step by step instructions are in the plugin help.

### UD Mobile alerts, step by step
1. On your phone, install the UD Mobile app, sign in to your eisy and allow notifications.
2. Open the UniFi Watch Configuration page, add the setting phone_alerts with the value yes, and press Save.
3. Optional: to alert one UD Mobile group only, add alert_group with the group name exactly as UD Mobile shows it.
4. Reload the eisy page, open the UniFi Watch controller node and press Send Test Alert. Your phone gets a test alert.

### Alexa alerts, step by step (requires the Alexa Devices plugin)
1. In the eisy plugin store, install Alexa Devices (version 2.2 or newer): https://github.com/macjeff/alexa-devices-eisy
2. In your Amazon account, turn on 2-step verification with an authenticator app (text message codes do not work).
3. On the Alexa Devices Configuration page enter your Amazon email and password.
4. Type a new 6 digit code from the authenticator app in code within about 30 seconds, press Save and restart Alexa Devices once.
5. Wait about 2 minutes until your Echo devices show as nodes.
6. On the UniFi Watch Configuration page add the setting alexa_alerts with the value yes and press Save. No restart is needed.
7. Reload the eisy page, open the UniFi Watch controller node and press Send Test Alert. Your Echo says: UniFi Watch. Test alert. Spoken alerts are working.
Optional: alexa_device picks one Echo by its name (for example Kitchen) or its number; leave it empty and every Echo speaks. Names need Alexa Devices 2.2 or newer. alexa_message sets your own wording.

### Pick which Echo speaks
By default every Echo speaks. To use just one:
1. In eisy-ui, open the Alexa Devices plugin and click its Announcements node.
2. Press Set Target. The list shows every Echo and speaker group with its number, like Kitchen (5) or Jeffs office (11). Do not choose one; just read it and close the list.
3. Open the UniFi Watch Configuration page, add the setting alexa_device, and type the name (Kitchen) or the number (5). Press Save.
4. Press Send Test Alert on the UniFi Watch controller node and listen. The Echo you picked should speak.
A name or a number both work. If two Echos have similar names, type the whole name. To pick the Echo for one message only, start alexa_message with [device Kitchen] or [device 5].

### Daily line report, step by step
1. On the UniFi Watch Configuration page add the setting report_time with a time such as 7:00 AM and press Save.
2. Turn on phone_alerts and/or alexa_alerts (steps above); the report is sent the same way.
3. Optional: add report_group to send the report to a different UD Mobile group than alert_group.
4. To try it now, press Send Test Alert on the controller node: it sends the report too.


7-day free trial, then $20.

FULLY COMPATIBLE WITH NEW EISY PLUGINS.

## Changelog

1.0.3 - December 31, 2026
- Fixed a start-up problem: after an eisy reboot it could stay at Not Signed In and never check UniFi.

1.0.2 - December 30, 2026
- The Echo for Alexa alerts can be chosen by its name (for example Kitchen) or its number. The Alexa instructions are rewritten step by step. Names need Alexa Devices 2.2 or newer.

1.0.1 - December 28, 2026
- Small internal change: an optional local file can add extras after each check. No change for you unless you use one.

1.0.0 - December 28, 2026
- First store release.

