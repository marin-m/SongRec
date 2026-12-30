#!/usr/bin/env python3

from songrec.acquisition.models.parsed_device import ParsedDevice
from songrec.utils.logging_central import LoggingCentral

from pprint import pformat
from logging import debug
from sys import argv

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GObject, GLib, Gst, Gio

# Should be run in a GLib event loop and
# return ParserDevice rows.


class AudioDeviceMonitor(GObject.Object):
    __gtype_name__ = 'AudioDeviceMonitor'

    monitor = GObject.Property(type=Gst.DeviceMonitor)

    parsed_devices = GObject.Property(type=Gio.ListStore)  # Of ParsedDevice

    def __init__(self):
        super().__init__()

        self.monitor = Gst.DeviceMonitor.new()
        self.monitor.add_filter('Audio')
        self.monitor.set_show_all_devices(True)
        self.monitor.start()

        self.parsed_devices = Gio.ListStore.new(ParsedDevice)

        self.parse_devices()

        # ⚠️ TODO: The bus of the main application shall call
        #  self.parse_devices() whenever Gst.MessageType.DEVICE_ADDED
        #  or Gst.MessageType.DEVICE_REMOVED messages are emitted
        #  by the device monitor

    def parse_devices(self):
        with self.parsed_devices.freeze_notify():
            self.parsed_devices.remove_all()

            id_to_object: dict[str, ParsedDevice] = {}

            for show_all in [False, True]:
                enumerator = Gst.DeviceMonitor.new()

                enumerator.add_filter('Audio')
                enumerator.set_show_all_devices(show_all)

                enumerator.get_devices()
                for dev in enumerator.get_devices():
                    if dev.get_path_string() not in id_to_object:
                        props_name, kv_props = self.struct_to_str(
                            dev.get_properties()
                        )

                        attrs = dict(
                            device_type=dev.__gtype__,
                            device_type_name=dev.__gtype__.name,
                            kv_props=kv_props,
                            is_monitor=kv_props.get('device.class')
                            == 'monitor',
                            shown_by_default=not show_all,
                            element_factory=dev.create_element,
                            gst_name=dev.get_name(),
                            gst_device_class=dev.get_device_class(),
                            gst_path_string=dev.get_path_string(),
                            internal_name=(
                                dev.__gtype__.name + '::' if show_all else ''
                            )
                            + next(
                                filter(
                                    None,
                                    [
                                        kv_props.get('node.name'),
                                        kv_props.get('device.name'),
                                        kv_props.get('alsa.id'),
                                    ],
                                ),
                                dev.get_display_name(),
                            ),
                            display_name=dev.get_display_name(),
                        )

                        if dev.get_device_class() == 'Audio/Source':
                            if attrs['is_monitor']:
                                attrs['internal_name'] += '.monitor'
                            debug(
                                'Adding sound device: '
                                + pformat(attrs, indent=1)
                            )
                            id_to_object[dev.get_path_string()] = ParsedDevice(
                                **attrs
                            )

                        elif dev.get_device_class() == 'Audio/Sink' and attrs[
                            'device_type_name'
                        ] in (
                            'GstPipeWireDevice',
                            'GstWasapiDevice',
                            'GstWasapi2Device',
                        ):
                            attrs.update(
                                dict(
                                    is_monitor=True,
                                    display_name='Monitor of '
                                    + attrs['display_name'],
                                    element_factory=lambda: print(
                                        '!!! ⚠️ TODO'
                                    ),
                                )
                            )
                            if attrs['is_monitor']:
                                attrs['internal_name'] += '.monitor'
                            debug(
                                'Adding monitor mode sound device: '
                                + pformat(attrs, indent=1)
                            )
                            id_to_object[dev.get_path_string()] = ParsedDevice(
                                **attrs
                            )

            for item in id_to_object.values():
                self.parsed_devices.append(item)

    def struct_to_str(
        self, struct: Gst.Structure
    ) -> tuple[str, dict[str, str]]:
        output = {}

        def foreach_proc(k, v) -> bool:
            output[k.as_str()] = v if isinstance(v, str) else repr(v)
            return True

        struct.foreach_id_str(foreach_proc)
        return struct.get_name(), output


if __name__ == '__main__':
    Gst.init(argv)
    loop = GLib.MainLoop.new(None, False)

    LoggingCentral(debug_mode=True)

    def g_main():
        try:
            print()
            mon = AudioDeviceMonitor()
            for device in mon.parsed_devices:
                print(
                    '==> Detected: path=%s, internal_name=%s, display_name=%r, monitor=%r, shown_by_default=%r'
                    % (
                        device.gst_path_string,
                        device.internal_name,
                        device.display_name,
                        device.is_monitor,
                        device.shown_by_default,
                    )
                )
            # ^ 🪧 Print devices to DEBUG logging

        finally:
            loop.quit()

    GLib.idle_add(g_main)
    loop.run()
