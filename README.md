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
1. In the eisy plugin store, install Alexa Devices (version 2.1 or newer): https://github.com/macjeff/alexa-devices-eisy
2. In your Amazon account, turn on 2-step verification with an authenticator app (text message codes do not work).
3. On the Alexa Devices Configuration page enter your Amazon email and password.
4. Type a new 6 digit code from the authenticator app in code within about 30 seconds, press Save and restart Alexa Devices once.
5. Wait about 2 minutes until your Echo devices show as nodes.
6. On the UniFi Watch Configuration page add the setting alexa_alerts with the value yes and press Save. No restart is needed.
7. Reload the eisy page, open the UniFi Watch controller node and press Send Test Alert. Your Echo says: UniFi Watch. Test alert. Spoken alerts are working.
Optional: alexa_device picks one Echo (empty or 0 = All Devices; otherwise its place in the Alexa Devices Target list). alexa_message sets your own wording.

### Daily line report, step by step
1. On the UniFi Watch Configuration page add the setting report_time with a time such as 7:00 AM and press Save.
2. Turn on phone_alerts and/or alexa_alerts (steps above); the report is sent the same way.
3. Optional: add report_group to send the report to a different UD Mobile group than alert_group.
4. To try it now, press Send Test Alert on the controller node: it sends the report too.


7-day free trial, then $20.

FULLY COMPATIBLE WITH NEW EISY PLUGINS.

## Changelog

1.0.1 - December 28, 2026
- Small internal change: an optional local file can add extras after each check. No change for you unless you use one.

1.0.0 - December 28, 2026
- First store release.

