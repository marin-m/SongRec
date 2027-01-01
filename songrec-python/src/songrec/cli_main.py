#!/usr/bin/env python3

# ⚠️ WIP 2027-01-01

from gettext import gettext as _, pgettext as C_
from logging import info, critical
from enum import IntEnum

from songrec.acquisition.monitor_devices import AudioDeviceMonitor
from songrec.acquisition.audio_listener import AudioListener

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GLib, GObject, Gst


class CLIOutputType(IntEnum):
    song_name = 1
    json = 2
    csv = 3


class CLIApplication:
    dev_monitor: AudioDeviceMonitor = None
    listener: AudioListener = None

    enable_mpris: bool
    list_devices: bool
    recognize_once: bool
    audio_device: str | None
    request_interval: int
    input_file: str | None
    output_type: CLIOutputType

    def __init__(
        self,
        enable_mpris: bool,
        list_devices: bool,
        recognize_once: bool,
        audio_device: str | None,
        request_interval: int,
        input_file: str | None,
        output_type: CLIOutputType,
    ):
        self.loop = GLib.MainLoop.new(None, False)

        self.enable_mpris = enable_mpris
        self.list_devices = list_devices
        self.recognize_once = recognize_once
        self.audio_device = audio_device
        self.request_interval = request_interval
        self.input_file = input_file
        self.output_type = output_type

        try:
            GLib.idle_add(self.process)

            self.loop.run()
        finally:
            # Cleanup threads, avoiding crash
            if self.listener:
                self.listener.stop()
            if self.dev_monitor:
                self.dev_monitor.stop()

    def process(self):
        monitor = AudioDeviceMonitor(
            exit_after_scan=self.list_devices, loop=self.loop
        )
        self.dev_monitor = monitor

        def scanned(*args):
            for device in monitor.parsed_devices:
                if (
                    not self.audio_device
                    or device.internal_name == self.audio_device
                ):
                    audio_src: Gst.Element = device.element_factory()
                    break
            else:
                if self.audio_device:
                    critical(_('Exiting: audio device not found'))
                else:
                    critical(_('Exiting: no audio devices found!'))
                exit(1)

            info(_('Using device %s'.replace('%s', device.internal_name)))

            def on_audio(listener: AudioListener, payload: bytes):
                info('Got %d bytes of s16le 16 KHz audio data' % len(payload))

                # ⚠️ TODO process data and query Shazam

            listener = AudioListener(audio_src)
            listener.audio_received.connect(on_audio)

            # Avoid garbage collection of the listener object
            self.listener = listener

        monitor.initial_scan.connect(scanned)

        return GLib.SOURCE_REMOVE
