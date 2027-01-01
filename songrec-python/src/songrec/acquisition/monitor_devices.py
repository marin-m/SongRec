#!/usr/bin/env python3

from songrec.acquisition.models.parsed_device import ParsedDevice
from songrec.utils.logging_central import LoggingCentral
from gettext import gettext as _, pgettext as C_

from logging import debug, info
from pprint import pformat
from sys import argv

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GObject, GLib, Gst, Gio

# Should be run in a GLib event loop and
# return ParserDevice rows.

PROMPT_HIDDEN_DEVICES = False


class AudioDeviceMonitor(GObject.Object):
    __gtype_name__ = 'AudioDeviceMonitor'

    monitor = GObject.Property(type=Gst.DeviceMonitor)
    initial_scan_done: bool = False
    monitoring_started: bool = False
    pending_refresh: bool = False

    exit_after_scan: bool = False
    loop = GObject.Property(type=GLib.MainLoop)

    parsed_devices = GObject.Property(type=Gio.ListStore)  # Of ParsedDevice

    def __init__(
        self, exit_after_scan: bool = False, loop: GLib.MainLoop | None = None
    ):
        super().__init__()

        self.parsed_devices = Gio.ListStore.new(ParsedDevice)

        self.exit_after_scan = exit_after_scan
        self.loop = loop

        self.setup_monitoring()

    @GObject.Signal
    def initial_scan(self):
        pass

    @GObject.Signal
    def devices_scanned(self):
        pass

    def setup_monitoring(self):

        self.monitor = Gst.DeviceMonitor.new()
        self.monitor.add_filter('Audio')
        self.monitor.set_show_all_devices(PROMPT_HIDDEN_DEVICES)

        bus = self.monitor.get_bus()
        bus.add_watch(GLib.PRIORITY_DEFAULT, self.on_bus_message)

        self.monitor.start()

        # ⚠️ The bus of the main application shall call
        #  self.parse_devices() whenever Gst.MessageType.DEVICE_ADDED
        #  or Gst.MessageType.DEVICE_REMOVED messages are emitted
        #  by the device monitor

    def stop(self):
        self.monitor.stop()

    def on_bus_message(self, bus: Gst.Bus, message: Gst.Message) -> bool:
        debug(
            '`on_bus_message` called: type=%r src=%r struct=%r details=%r',
            message.type,
            message.src,
            self.struct_to_dict(message.get_structure()),
            self.struct_to_dict(message.get_details())
            if message.get_details()
            else None,
        )

        if message.type == Gst.MessageType.DEVICE_MONITOR_STARTED:
            self.monitoring_started = True

        elif message.type == Gst.MessageType.DEVICE_ADDED:
            dev = message.get_structure().get_value('device')
            (info if self.monitoring_started else debug)(
                'Audio device added: %s (%s)',
                dev.get_path_string(),
                dev.get_display_name(),
            )

        elif message.type == Gst.MessageType.DEVICE_REMOVED:
            dev = message.get_structure().get_value('device')
            (info if self.monitoring_started else debug)(
                'Audio device removed: %s (%s)',
                dev.get_path_string(),
                dev.get_display_name(),
            )

        elif message.type == Gst.MessageType.DEVICE_CHANGED:
            dev = message.get_structure().get_value('device')
            (info if self.monitoring_started else debug)(
                'Audio device changed: %s (%s)',
                dev.get_path_string(),
                dev.get_display_name(),
            )

        if self.monitoring_started:
            if message.type == Gst.MessageType.DEVICE_MONITOR_STARTED:
                self.parse_devices()
                if not self.initial_scan_done:
                    self.initial_scan_done = True
                    self.initial_scan.emit()
            elif not self.pending_refresh:
                self.pending_refresh = True
                GLib.idle_add(self.refresh_data, priority=GLib.PRIORITY_LOW)

        return True

    def refresh_data(self):
        info('Resetting device list...')

        self.pending_refresh = False

        self.monitor.stop()

        self.monitor.get_bus().remove_watch()

        self.monitoring_started = False
        self.setup_monitoring()

    def parse_devices(self):
        with self.parsed_devices.freeze_notify():
            self.parsed_devices.remove_all()

            id_to_object: dict[str, ParsedDevice] = {}

            for show_all in (
                [False, True] if PROMPT_HIDDEN_DEVICES else [False]
            ):
                self.monitor.set_show_all_devices(show_all)
                self.monitor.get_devices()
                for dev in self.monitor.get_devices():
                    props_name, kv_props = self.struct_to_dict(
                        dev.get_properties()
                    )

                    internal_name = next(
                        filter(
                            None,
                            [
                                kv_props.get('node.name'),
                                kv_props.get('device.name'),
                                kv_props.get('alsa.components'),
                            ],
                        ),
                        dev.get_display_name(),
                    )

                    internal_name_full = (
                        dev.__gtype__.name + '::' + internal_name
                    )

                    if internal_name_full in id_to_object:
                        continue

                    attrs = dict(
                        device_type=dev.__gtype__,
                        device_type_name=dev.__gtype__.name,
                        kv_props=kv_props,
                        is_monitor=kv_props.get('device.class') == 'monitor',
                        shown_by_default=not show_all,
                        element_factory=dev.create_element,
                        gst_name=dev.get_name(),
                        gst_device_class=dev.get_device_class(),
                        gst_path_string=dev.get_path_string(),
                        internal_name=internal_name_full
                        if show_all
                        else internal_name,
                        display_name=dev.get_display_name(),
                    )

                    if dev.get_device_class() == 'Audio/Source':
                        if attrs['is_monitor']:
                            attrs['internal_name'] += '.monitor'
                        debug(
                            'Adding sound device: ' + pformat(attrs, indent=1)
                        )
                        id_to_object[internal_name_full] = ParsedDevice(
                            **attrs
                        )

                    elif dev.get_device_class() == 'Audio/Sink' and attrs[
                        'device_type_name'
                    ] in (
                        'GstPipeWireDevice',
                        'GstWasapiDevice',
                        'GstWasapi2Device',
                    ):

                        def pw_el_factory():
                            el = Gst.ElementFactory.make('pipewiresrc')
                            el.set_property(
                                'target-object', kv_props['node.name']
                            )
                            el.set_property(
                                'stream-properties',
                                Gst.Structure.new_from_string(
                                    'props,stream.capture.sink=true'
                                ),
                            )
                            return el

                        def wasapi_el_factory():
                            el = Gst.ElementFactory.make('wasapisrc')
                            el.set_property('device', kv_props['device.id'])
                            el.set_property('loopback', True)
                            return el

                        def wasapi2_el_factory():
                            el = Gst.ElementFactory.make('wasapi2src')
                            el.set_property('device', kv_props['device.id'])
                            el.set_property('loopback', True)
                            return el

                        attrs.update(
                            dict(
                                is_monitor=True,
                                display_name='Monitor of '
                                + attrs['display_name'],
                                element_factory={
                                    'GstPipeWireDevice': pw_el_factory,
                                    'GstWasapiDevice': wasapi_el_factory,
                                    'GstWasapi2Device': wasapi2_el_factory,
                                }[attrs['device_type_name']],
                            )
                        )
                        if attrs['is_monitor']:
                            attrs['internal_name'] += '.monitor'
                        debug(
                            'Adding monitor mode sound device: '
                            + pformat(attrs, indent=1)
                        )
                        id_to_object[internal_name_full] = ParsedDevice(
                            **attrs
                        )
            self.monitor.set_show_all_devices(PROMPT_HIDDEN_DEVICES)

            for item in id_to_object.values():
                self.parsed_devices.append(item)

        for device in self.parsed_devices:
            info(
                '%s %s (%s)'
                % (
                    _('Available device:'),
                    device.internal_name,
                    device.display_name,
                )
            )

        self.devices_scanned.emit()

        if self.exit_after_scan:
            self.loop.quit()

        return GLib.SOURCE_REMOVE

    def struct_to_dict(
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

    LoggingCentral(verbosity_level=3)

    def g_main():
        try:
            AudioDeviceMonitor()

        finally:
            pass  # loop.quit()
        return GLib.SOURCE_REMOVE

    GLib.idle_add(g_main)
    loop.run()
