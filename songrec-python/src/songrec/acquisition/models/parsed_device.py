#!/usr/bin/env python3

from gi.repository import GObject


class ParsedDevice(GObject.Object):
    __gtype_name__ = 'ParsedDevice'

    device_type = GObject.Property(
        type=object
    )  # GObject.GType, subtype of Gst.Device
    device_type_name = GObject.Property(type=str)

    is_monitor = GObject.Property(type=bool, default=False)
    shown_by_default = GObject.Property(type=bool, default=True)

    element_factory = GObject.Property(
        type=object
    )  # Callable[[], Gst.Element]

    kv_props = GObject.Property(type=object)  # dict[str, object]

    gst_name = GObject.Property(type=str)
    gst_device_class = GObject.Property(type=str)
    gst_path_string = GObject.Property(type=str)

    internal_name = GObject.Property(type=str)
    display_name = GObject.Property(type=str)

    # Should provide rows for all known audio devices, aka those returned by Gst.DeviceMonitor.get_devices when loopbackable + for PulseAudio monitor devices

    # Should contain an `element_factory` callback field, pointing to Gst.Device.create_element when returned directly by Gst.DeviceMonitor.get_devices, and to a custom Gst.Element generating functionfor PulseAudio monitor devices
