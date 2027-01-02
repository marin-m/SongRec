#!/usr/bin/env python3

# ⚠️ WIP 2027-01-01

from gettext import gettext as _, pgettext as C_
from logging import info, critical
from enum import IntEnum

from songrec.acquisition.monitor_devices import AudioDeviceMonitor
from songrec.acquisition.audio_recognizer import AudioRecognizer

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GLib, GObject, Gst


class CLIOutputType(IntEnum):
    song_name = 1
    json = 2
    csv = 3


class CLIApplication:
    dev_monitor: AudioDeviceMonitor = None
    recognizer: AudioRecognizer = None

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
            if self.input_file is None:
                GLib.idle_add(self.process_audio_device)

            self.loop.run()
        finally:
            # Cleanup threads, avoiding crash
            if self.recognizer:
                self.recognizer.stop()
            if self.dev_monitor:
                self.dev_monitor.stop()

    def process_audio_device(self):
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

            def on_songrec(recognizer: AudioRecognizer, data: dict):
                info('Got song recognition data: %r' % data)

                if self.recognize_once:
                    self.loop.quit()

            def on_fingerprint(recognizer: AudioRecognizer, fingerprint: str):
                info('Got song fingerprint: %s' % fingerprint)

            recognizer = AudioRecognizer(audio_src)
            recognizer.got_fingerprint.connect(on_fingerprint)
            recognizer.song_recognized.connect(on_songrec)

            # Avoid garbage collection of the recognizer object
            self.recognizer = recognizer

        monitor.initial_scan.connect(scanned)

        return GLib.SOURCE_REMOVE
