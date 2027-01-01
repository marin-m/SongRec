#!/usr/bin/env python3
from gettext import gettext as _, pgettext as C_
from logging import info

from songrec.acquisition.audio_listener import AudioListener

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GLib, GObject, Gst


class AudioRecognizer:
    __gtype_name__ = 'AudioListener'

    audio_listener: AudioListener

    def __init__(self, audio_src: Gst.Element):

        super().__init__()

        self.audio_listener = AudioListener(audio_src)

        self.audio_listener.audio_received.connect(self.on_buffer)

    @GObject.Signal
    def got_fingerprint(self, fingerprint: str):
        pass  # ⚠️ TODO

    @GObject.Signal
    def song_recognized(self, data: object):
        pass  # ⚠️ TODO

    def set_audio_source(self, audio_src: Gst.Element):

        self.audio_listener.set_audio_source(audio_src)

    def stop(self):

        self.audio_listener.stop()

    def on_buffer(self, listener: AudioListener, s16le_16khz_mono_data: bytes):
        info(
            'Got %d bytes of s16le 16 KHz audio data'
            % len(s16le_16khz_mono_data)
        )

        # ⚠️ TODO process data and query Shazam
        # See `microphone_thread.rs` § `write_data` for code
        # to port
