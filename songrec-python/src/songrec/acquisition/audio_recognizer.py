#!/usr/bin/env python3
from gettext import gettext as _, pgettext as C_
from threading import Thread
from struct import unpack
from logging import info

from songrec.fingerprinting.communication import recognize_song_from_signature
from songrec.fingerprinting.signature_format import DecodedMessage
from songrec.fingerprinting.algorithm import SignatureGenerator
from songrec.acquisition.audio_listener import AudioListener

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GLib, GObject, Gst


class AudioRecognizer(GObject.Object):
    __gtype_name__ = 'AudioRecognizer'

    audio_listener: AudioListener

    twelve_seconds_buffer: list[int]
    processing_already_ongoing: bool = False
    number_unprocessed_samples: int = 0
    number_unmeasured_samples: int = 0

    BUF_HZ = 16000
    BUF_SECS = 12
    BUF_LEN = BUF_HZ * BUF_SECS

    def __init__(self, audio_src: Gst.Element):

        super().__init__()

        self.twelve_seconds_buffer = [0] * self.BUF_LEN

        self.audio_listener = AudioListener(audio_src)

        self.audio_listener.audio_received.connect(self.on_buffer)

    @GObject.Signal
    def got_fingerprint(self, fingerprint: str):
        pass

    @GObject.Signal
    def got_volume_percent(self, percent: float):
        pass

    @GObject.Signal
    def song_recognized(self, data: object):
        pass

    def set_audio_source(self, audio_src: Gst.Element):

        self.audio_listener.set_audio_source(audio_src)

    def stop(self):

        self.audio_listener.stop()

    def on_buffer(self, listener: AudioListener, s16le_16khz_mono_data: bytes):
        info(
            'Got %d bytes of s16le 16 KHz audio data'
            % len(s16le_16khz_mono_data)
        )

        # ⚠️ WIP:
        # See `microphone_thread.rs` § `write_data` for code
        # to port

        raw_pcm_samples = unpack(
            '<%dh' % (len(s16le_16khz_mono_data) // 2), s16le_16khz_mono_data
        )

        request_interval_secs = 10  # ⚠️ TODO load from prefs file

        if len(raw_pcm_samples) >= self.BUF_LEN:
            self.twelve_seconds_buffer = list(raw_pcm_samples[-self.BUF_LEN :])
        else:
            self.twelve_seconds_buffer = self.twelve_seconds_buffer[
                len(raw_pcm_samples) :
            ] + list(raw_pcm_samples)

        self.number_unprocessed_samples += len(raw_pcm_samples)

        if (
            self.number_unprocessed_samples
            >= self.BUF_HZ * request_interval_secs
        ) and not self.processing_already_ongoing:
            self.processing_already_ongoing = True

            # Do processing in background thread
            def processing_thread():
                # ⚠️ TODO add Rust implementation support
                if any(self.twelve_seconds_buffer):
                    # Query Shazam recognition HERE,
                    # then trigger signals
                    signature: DecodedMessage = (
                        SignatureGenerator.make_signature_from_buffer(
                            self.twelve_seconds_buffer
                        )
                    )

                    def got_signature():

                        try:
                            self.got_fingerprint.emit(
                                signature.encode_to_uri()
                            )

                            # ⚠️ TODO Use libsoup for async
                            self.song_recognized.emit(
                                recognize_song_from_signature(signature)
                            )

                            self.number_unprocessed_samples = 0

                        finally:
                            self.processing_already_ongoing = False

                        return GLib.SOURCE_REMOVE

                    GLib.idle_add(got_signature)

            thread = Thread(target=processing_thread)
            thread.daemon = True
            thread.start()

        # Do microphone volume measurement every 24th of second (so that we can
        # update it at 24 FPS) and over the last two 100th of second (so that we
        # can be sure to measure volume for at most 100 Hz)

        self.number_unmeasured_samples += len(raw_pcm_samples)

        if self.number_unmeasured_samples >= self.BUF_HZ / 24:
            max_amplitude = max(
                map(abs, self.twelve_seconds_buffer[-16000 // 100 * 2 :])
            )
            max_amplitude_percent = max_amplitude / (2**15 - 1) * 100

            self.got_volume_percent.emit(max_amplitude_percent)

            self.number_unmeasured_samples = 0
