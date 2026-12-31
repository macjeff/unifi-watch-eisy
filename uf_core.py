"""Work for UniFi Watch. Plain functions only. Reads, never writes."""

import json
import os
import re
import threading
import time
import types

import udi_interface

LOGGER = udi_interface.LOGGER

BASE = "https://api.ui.com"
ORDER = ("Primary", "Secondary", "Backup")
REPORT_SECONDS = 900
SPEED_PATH = "/proxy/network/v2/api/site/default/speedtest"


def get(mgr, path):
    """The data list of one reply."""
    import requests
    reply = requests.get(BASE + path, timeout=30, headers={
        "X-API-Key": str(mgr.params.get("api_key") or "").strip(), "Accept": "application/json"})
    if reply.status_code in (401, 403):
        raise PermissionError("key refused")
    if reply.status_code != 200:
        raise IOError("answered %d" % reply.status_code)
    data = reply.json().get("data")
    return data if isinstance(data, list) else []


def newest_speeds(rows):
    """{wan group in lower case: newest saved speed test}."""
    found = {}
    for row in rows:
        key = str(row.get("wan_networkgroup") or "").lower()
        if key and (row.get("time") or 0) >= (found.get(key, {}).get("time") or 0):
            found[key] = row
    return found


def speeds(mgr):
    """Saved speed tests read from the console on the local network.

    None when the two settings are blank or the console could not be read."""
    address = str(mgr.params.get("unifi_address") or "").strip().rstrip("/")
    key = str(mgr.params.get("unifi_local_key") or "").strip()
    if not address or not key:
        notice(mgr, "local", None)
        return None
    if "://" not in address:
        address = "https://" + address
    try:
        import requests
        import urllib3
        # a UniFi console on the local network has its own certificate, which cannot be checked
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        reply = requests.get(address + SPEED_PATH, timeout=20, verify=False, headers={
            "X-API-Key": key, "Accept": "application/json"})
        if reply.status_code in (401, 403):
            notice(mgr, "local", "Your UniFi did not accept <b>unifi_local_key</b>. Make a new "
                                 "local key and press Save.")
            return None
        if reply.status_code != 200:
            raise IOError("answered %d" % reply.status_code)
        data = reply.json()
        rows = data.get("data") if isinstance(data, dict) else data
        notice(mgr, "local", None)
        return newest_speeds(rows or [])
    except Exception as ex:
        LOGGER.warning("No speed tests from the local address: %s" % type(ex).__name__)
        return None


def when(stamp):
    """'Dec 13 8∶45 PM' from UniFi's milliseconds."""
    moment = time.localtime(stamp / 1000.0)
    hour = moment.tm_hour % 12 or 12
    return "%s %d %d∶%02d %s" % (time.strftime("%b", moment), moment.tm_mday, hour,
                                    moment.tm_min, "PM" if moment.tm_hour >= 12 else "AM")


_SPEED_LABELS = {}


def push_speed_names(node):
    """Tell the eisy the date words for Last Speed Test (index 0 is Never, then one per WAN)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profile.json")
    with open(path, "r", encoding="utf-8") as f:
        profile = json.load(f)
    names = {"0": "Never"}
    for idx, label in _SPEED_LABELS.values():
        names[str(idx)] = label
    for editor in profile.get("editors", []):
        if editor.get("id") == "uf_tested":
            editor["ranges"] = [{"uom": "25", "subset": "0-%d" % max(int(k) for k in names), "names": names}]
    node.poly.updateJsonProfile(profile, {"waitResponse": True})


def show_speed(node, row):
    if not row:
        node.setDriver("GV6", 0, uom=25, text="Never")
        return
    node.setDriver("GV4", int(round(float(row.get("download_mbps") or 0))))
    node.setDriver("GV5", int(round(float(row.get("upload_mbps") or 0))))
    label = when(row.get("time") or 0)
    entry = _SPEED_LABELS.get(node.address)
    if entry is None or entry[1] != label:
        idx = entry[0] if entry else len(_SPEED_LABELS) + 1
        _SPEED_LABELS[node.address] = (idx, label)
        try:
            push_speed_names(node)
        except Exception as ex:
            LOGGER.warning("Could not publish speed test date: %s" % type(ex).__name__)
    node.setDriver("GV6", _SPEED_LABELS[node.address][0], uom=25, text=label)


def host_name(host):
    state = host.get("reportedState") or {}
    return str(state.get("name") or state.get("hostname") or "")


def choose_host(hosts, wanted):
    for host in hosts:
        if not wanted or wanted.lower() == host_name(host).lower():
            return host
    return None


def devices_in(groups, host_id):
    """[(address, name, status, firmware)] of one console."""
    found = []
    for group in groups:
        if group.get("hostId") != host_id:
            continue
        for item in group.get("devices") or []:
            mac = re.sub("[^0-9a-f]", "", str(item.get("mac") or "").lower())
            if not mac:
                continue
            state = str(item.get("status") or "").lower()
            status = 1 if state == "online" else 0 if state == "offline" else 2
            firmware = 1 if str(item.get("firmwareStatus") or "") == "updateAvailable" else 0
            found.append((mac[-12:], str(item.get("name") or item.get("model") or mac), status, firmware))
    return found


def wans_in(site):
    """[(key, order 1.., provider, info)] in failover order."""
    wans = (site.get("statistics") or {}).get("wans") or {}
    ranked = sorted(wans.items(), key=lambda kv: (kv[1].get("failoverPriority") or 99, kv[0]))
    return [(key, number, str((info.get("ispInfo") or {}).get("name") or key), info)
            for number, (key, info) in enumerate(ranked, 1)]


def active_wan(site, host, wans):
    """The key of the connection in use, or None.

    The console's public address says which. When a provider shares addresses it may not
    match, so then the provider UniFi names for the site is used."""
    up = [item for item in wans if item[3].get("portUp")]
    address = host.get("ipAddress")
    for key, _, _, info in up:
        if address and info.get("externalIp") == address:
            return key
    provider = ((site.get("statistics") or {}).get("ispInfo") or {}).get("asn")
    for key, _, _, info in up:
        if provider and (info.get("ispInfo") or {}).get("asn") == provider:
            return key
    return up[0][0] if up else None


def periods_for(entries, host_id):
    """The list of 5-minute periods UniFi returned for one host's internet report."""
    for entry in entries:
        if entry.get("hostId") == host_id and entry.get("periods"):
            return entry["periods"]
    return []


def latest_report(periods):
    """{wan key in lower case: numbers} from the newest of a host's periods."""
    if not periods:
        return {}
    newest = max(periods, key=lambda p: str(p.get("metricTime")))
    return newest.get("data") or {}


def daily_summary(periods):
    """{wan key in lower case: (checks seen, average packet loss %, outage periods)} across
    every 5-minute period UniFi returned for the last 24 hours (up to 288 of them). An
    "outage period" is one UniFi marked as less than 100% up."""
    totals = {}
    for period in periods:
        for key, numbers in (period.get("data") or {}).items():
            key = key.lower()
            row = totals.setdefault(key, [0, 0.0, 0])
            row[0] += 1
            row[1] += float(numbers.get("packetLoss") or 0)
            uptime = numbers.get("uptime")
            if uptime is not None and float(uptime) < 100:
                row[2] += 1
    return {key: (checks, round(loss_sum / checks, 1) if checks else 0.0, outages)
            for key, (checks, loss_sum, outages) in totals.items()}


def begin(controller, persist_dir, params):
    try:
        with open(os.path.join(persist_dir, "nodes.json"), "r", encoding="utf-8") as f:
            known = json.load(f)
    except (OSError, ValueError):
        known = {}
    return types.SimpleNamespace(
        ctl=controller, poly=controller.poly, folder=persist_dir, params=dict(params or {}),
        known=known, nodes={}, report={}, daily={}, reported=0.0, checked=0.0, fails=0,
        blocked=False, started=False, lock=threading.Lock())


def add_node(mgr, address, name, kind):
    """True when the node was just added."""
    if address in mgr.nodes:
        return False
    import uf_node
    cls = getattr(uf_node, kind)
    node = cls(mgr.poly, mgr.ctl.address, address, mgr.poly.getValidName(name) or address)
    mgr.poly.addNode(node)
    mgr.nodes[address] = node
    return True


def start(mgr):
    def first():
        # right after an eisy boot the eisy can refuse the first connection; keep trying until the
        # nodes are added, otherwise the plugin would sit at "Not Signed In" and never check UniFi
        while True:
            try:
                add_node(mgr, "inet", "UniFi Internet", "InternetNode")
                for address, name in list(mgr.known.items()):
                    add_node(mgr, address, name, "DeviceNode")
                break
            except Exception as ex:
                LOGGER.warning("UniFi Watch could not add its nodes yet, trying again: %s" % type(ex).__name__)
                time.sleep(15)
        time.sleep(5)
        mgr.started = True
        run(mgr)

    threading.Thread(target=first, daemon=True).start()


def params(mgr, values):
    changed = dict(values) != mgr.params
    mgr.params = dict(values)
    if mgr.started and changed:
        mgr.blocked, mgr.fails, mgr.reported = False, 0, 0.0
        check(mgr)


def tick(mgr):
    if mgr.started:
        threading.Thread(target=run, args=(mgr,), daemon=True).start()


def check(mgr):
    mgr.checked = 0.0
    tick(mgr)


def every(mgr):
    try:
        minutes = int(float(str(mgr.params.get("check_minutes") or 2)))
    except ValueError:
        minutes = 2
    return min(max(minutes, 1), 30) * 60 - 30


def notice(mgr, key, text):
    if text:
        mgr.poly.Notices[key] = text
    elif key in mgr.poly.Notices:
        mgr.poly.Notices.delete(key)


def signed_in(mgr, value):
    mgr.nodes["inet"].setDriver("GV1", value)


def read(mgr):
    host = choose_host(get(mgr, "/v1/hosts"), str(mgr.params.get("console") or "").strip())
    if host is None:
        notice(mgr, "console", "No console with that name was found. Check <b>console</b> in "
                               "Configuration.")
        return
    notice(mgr, "console", None)
    sites = [s for s in get(mgr, "/v1/sites") if s.get("hostId") == host.get("id")]
    devices = devices_in(get(mgr, "/v1/devices"), host.get("id"))
    if time.time() - mgr.reported >= REPORT_SECONDS:
        try:
            periods = periods_for(get(mgr, "/v1/isp-metrics/5m?duration=24h"), host.get("id"))
            mgr.report = latest_report(periods)
            mgr.daily = daily_summary(periods)
            mgr.reported = time.time()
        except IOError as ex:
            LOGGER.warning("No internet report: %s" % ex)
    show(mgr, host, sites[0] if sites else {}, devices, speeds(mgr))


def run(mgr):
    if not mgr.lock.acquire(blocking=False):
        return
    try:
        if not str(mgr.params.get("api_key") or "").strip():
            notice(mgr, "setup", "Open Configuration and follow the steps there to add your "
                                 "UniFi API key.")
            signed_in(mgr, 0)
            return
        notice(mgr, "setup", None)
        if mgr.blocked or time.time() - mgr.checked < every(mgr):
            return
        read(mgr)
        mgr.checked, mgr.fails = time.time(), 0
        notice(mgr, "key", None)
        signed_in(mgr, 1)
    except PermissionError:
        mgr.blocked = True
        notice(mgr, "key", "UniFi did not accept the API key. Make a new one and press Save.")
        signed_in(mgr, 0)
    except Exception as ex:
        mgr.fails += 1
        LOGGER.warning("UniFi check failed (%d in a row): %s" % (mgr.fails, type(ex).__name__))
        if mgr.fails >= 3:
            signed_in(mgr, 2)
    finally:
        mgr.lock.release()


def show(mgr, host, site, devices, tests):
    wans = wans_in(site)
    active = active_wan(site, host, wans)
    added = False
    for key, number, provider, _ in wans:
        label = ORDER[number - 1] if number <= len(ORDER) else "Other"
        added = add_node(mgr, key.lower(), "%s - %s" % (label, provider), "WanNode") or added
    new_device = False
    for address, name, _, _ in devices:
        new_device = add_node(mgr, address, name, "DeviceNode") or new_device
        mgr.known[address] = name
    if new_device:
        with open(os.path.join(mgr.folder, "nodes.json"), "w", encoding="utf-8") as f:
            json.dump(mgr.known, f)
    if added or new_device:
        time.sleep(5)
    current = 0
    for key, number, _, info in wans:
        node = mgr.nodes[key.lower()]
        node.setDriver("ST", 1 if key == active else 2 if info.get("portUp") else 0)
        if key == active:
            current = number if number <= len(ORDER) else 4
        if tests is not None:
            show_speed(node, tests.get(key.lower()))
        numbers = mgr.report.get(key.lower())
        if numbers:
            node.setDriver("GV1", int(numbers.get("avgLatency") or 0))
            node.setDriver("GV2", round(float(numbers.get("packetLoss") or 0), 1))
            node.setDriver("GV3", round(float(numbers.get("uptime") or 0), 1))
        daily = mgr.daily.get(key.lower())
        if daily:
            checks, avg_loss, outages = daily
            node.setDriver("GV7", checks)
            node.setDriver("GV8", avg_loss)
            node.setDriver("GV9", outages)
    if wans:
        mgr.nodes["inet"].setDriver("ST", current)
    for address, _, status, firmware in devices:
        node = mgr.nodes[address]
        node.setDriver("ST", status)
        node.setDriver("GV1", firmware)
    mgr.nodes["inet"].setDriver("GV2", sum(1 for d in devices if d[2] == 0))
    _ext_call("after_show", mgr, wans, active)


_EXT = []


def local_extension():
    """Optional local_extension.py next to this file, for one install's own extras.
    It may define after_show(mgr, wans, active). No file: nothing changes. A broken file is ignored."""
    if not _EXT:
        mod = None
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "local_extension.py")
        if os.path.exists(path):
            try:
                import importlib.util
                spec = importlib.util.spec_from_file_location("uf_local_extension", path)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
            except Exception as ex:
                LOGGER.warning("local_extension.py ignored: %s" % type(ex).__name__)
                mod = None
        _EXT.append(mod)
    return _EXT[0]


def _ext_call(name, *args):
    ext = local_extension()
    fn = getattr(ext, name, None) if ext else None
    if fn:
        try:
            fn(*args)
        except Exception as ex:
            LOGGER.warning("local_extension %s failed: %s" % (name, type(ex).__name__))
