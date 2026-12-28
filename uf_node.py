"""The UniFi nodes."""

import udi_interface


class InternetNode(udi_interface.Node):
    id = 'unet'
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 25, 'name': 'Active Connection'},
        {'driver': 'GV1', 'value': 0, 'uom': 25},
        {'driver': 'GV2', 'value': 0, 'uom': 56},
    ]


class WanNode(udi_interface.Node):
    id = 'uwan'
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 25, 'name': 'Status'},
        {'driver': 'GV4', 'value': 0, 'uom': 56},
        {'driver': 'GV5', 'value': 0, 'uom': 56},
        {'driver': 'GV6', 'value': 0, 'uom': 25},
        {'driver': 'GV1', 'value': 0, 'uom': 42},
        {'driver': 'GV2', 'value': 0, 'uom': 51},
        {'driver': 'GV3', 'value': 0, 'uom': 51},
        {'driver': 'GV7', 'value': 0, 'uom': 56},
        {'driver': 'GV8', 'value': 0, 'uom': 51},
        {'driver': 'GV9', 'value': 0, 'uom': 56},
    ]


class DeviceNode(udi_interface.Node):
    id = 'udev'
    drivers = [
        {'driver': 'ST', 'value': 2, 'uom': 25, 'name': 'Status'},
        {'driver': 'GV1', 'value': 0, 'uom': 25},
    ]
