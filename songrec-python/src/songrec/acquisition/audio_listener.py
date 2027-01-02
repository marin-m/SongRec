#!/usr/bin/env python3
from gettext import gettext as _, pgettext as C_
from logging import info

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GLib, GObject, Gst

# ⚠️ WIP 2026-12-31


class AudioListener(GObject.Object):
    __gtype_name__ = 'AudioListener'

    pipeline: Gst.Pipeline = None

    def __init__(self, audio_src: Gst.Element):

        super().__init__()

        self.set_audio_source(audio_src)

    def set_audio_source(self, audio_src: Gst.Element):
        caps = Gst.Caps.from_string(
            'audio/x-raw, format=S16LE, channels=1, rate=16000, layout=interleaved'
        )

        if self.pipeline:
            self.stop()
        self.pipeline = Gst.Pipeline()

        audioconvert = Gst.ElementFactory.make('audioconvert', 'convert')
        audioresample = Gst.ElementFactory.make('audioresample', 'resample')

        sink = Gst.ElementFactory.make('appsink', 'sink')
        sink.set_property('emit-signals', True)

        sink.connect('new-sample', self.on_buffer)

        self.pipeline.add(audio_src)
        self.pipeline.add(audioconvert)
        self.pipeline.add(audioresample)
        self.pipeline.add(sink)

        assert audio_src.link(audioconvert)
        assert audioconvert.link(audioresample)
        assert audioresample.link_filtered(sink, caps)

        self.pipeline.set_state(Gst.State.PLAYING)

        bus = self.pipeline.get_bus()
        bus.add_signal_watch()
        bus.connect('message', self.on_message)

    def stop(self):
        self.pipeline.set_state(Gst.State.NULL)

    @GObject.Signal
    def audio_received(self, payload: object):
        pass

    def on_buffer(self, sink: Gst.AppSink):
        sample = sink.emit('pull-sample')
        buf = sample.get_buffer()
        data: bytes = buf.extract_dup(0, GObject.G_MAXSIZE)

        self.audio_received.emit(data)

        """
        caps = sample.get_caps()
        metadata = []

        def process_meta(bus: Gst.Bus, meta: Gst.Meta):
            metadata.append(meta)
            return True

        buf.foreach_meta(process_meta)
        caps_format = [
            struct_to_dict(caps.get_structure(idx))
            for idx in range(caps.get_size())
        ]
        info(
            'ℹ️ sink.on_buffer called on %r (%r): [%d bytes]',
            caps_format,
            metadata,
            len(data),
        )
        """
        return False

    def struct_to_dict(
        self,
        struct: Gst.Structure,
    ) -> tuple[str, dict[str, str]]:
        output = {}

        def foreach_proc(k, v) -> bool:
            output[k.as_str()] = v if isinstance(v, str) else repr(v)
            return True

        struct.foreach_id_str(foreach_proc)
        return struct.get_name(), output

    def on_message(self, bus: Gst.Bus, message: Gst.Message):
        info(
            'ℹ️ pipeline.on_message called: type=%r src=%r struct=%r details=%r',
            message.type,
            message.src,
            self.struct_to_dict(message.get_structure())
            if message.get_structure()
            else None,
            self.struct_to_dict(message.get_details())
            if message.get_details()
            else None,
        )
