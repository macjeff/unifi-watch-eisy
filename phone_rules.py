"""Which node values send a phone alert."""
TITLE = 'UniFi Watch'
# (nodedef, driver, label, bad values or 'count', words, good values)
RULES = [('unet', 'ST', 'internet', {0, 2, 3}, {0: 'No Internet', 1: 'on Primary', 2: 'on Secondary', 3: 'on Backup'}, {1}), ('udev', 'ST', 'devices offline', {0}, {0: 'Offline', 1: 'Online', 2: 'Unknown'}, {1}), ('uwan', 'ST', 'line', {0}, {0: 'Down', 1: 'Active', 2: 'Standby'}, {1, 2}), ('udev', 'GV1', 'firmware', {1}, {0: 'Up To Date', 1: 'Update Available'}, {0})]
QUIET = ('firmware',)
PHRASE = {'devices offline': {'any': 'device offline'}, 'line': {'any': 'internet line down'}, 'firmware': {'any': 'firmware update'}}


def report(nodes, text, number):
    """The daily report: the last 24 hours of each internet line."""
    parts = []
    for n in nodes:
        if n.id != 'uwan' or not number(n, 'GV7'):
            continue
        parts.append('%s: %d checks, %s percent average loss, %d outages' % (
            n.name, number(n, 'GV7'), (n.getDriver('GV8') or 0), number(n, 'GV9') or 0))
    return 'Internet lines, last 24 hours. ' + '. '.join(parts) if parts else ''

