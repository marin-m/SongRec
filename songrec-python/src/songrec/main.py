#!/usr/bin/env python3
from gettext import gettext as _, pgettext as C_
from click_default_group import DefaultGroup
from os.path import dirname, realpath
from logging import critical, info
from dataclasses import dataclass
from sys import argv, path
import click

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GLib, GObject, Gst

SCRIPT_DIR = dirname(realpath(__file__))
SRC_DIR = dirname(realpath(SCRIPT_DIR))

path.append(SRC_DIR)

from songrec.acquisition.monitor_devices import AudioDeviceMonitor
from songrec.utils.logging_central import LoggingCentral


@dataclass
class MainContext:
    verbosity_level: int


@click.group(
    cls=DefaultGroup,
    help=_('An open-source Shazam client for Linux, written in Rust.'),
    default='gui',
    context_settings=dict(help_option_names=['-h', '--help']),
)
@click.version_option(None, '-V', '--version')
@click.option(
    '-v',
    '--verbose',
    count=True,
    help='\b\n'
    + _("""-v: Set the log level to DEBUG instead of INFO for SongRec-related messages
-vv: Set the log level to DEBUG for SongRec-related messages and INFO for library-related messages
-vvv: Set the log level to DEBUG for all libraries"""),
)
@click.pass_context
def songrec(ctx, verbose):
    ctx.obj = MainContext(verbose)

    Gst.init(argv)
    LoggingCentral(verbose)

    pass  # XX WIP =)


@songrec.command()
@click.option(
    '-l',
    '--list-devices',
    help=_('List available audio devices and quit'),
    is_flag=True,
)
@click.option(
    '-d',
    '--audio-device',
    help=_('Specify the audio device to use'),
)
@click.option(
    '-i',
    '--request-interval',
    help=_(
        'Shazam interval between requests in seconds, by default 10 (increase if you are rate-limited)'
    ),
    type=click.IntRange(1),
    default=10,
)
@click.pass_context
def microphone_to_recognized_song(
    ctx,
    list_devices: bool,
    audio_device: str | None,
    request_interval: int = 10,
):
    loop = GLib.MainLoop.new(None, False)

    def g_main():
        # print('WIP %r %r %d' % (list_devices, audio_device, request_interval))

        monitor = AudioDeviceMonitor(exit_after_scan=list_devices, loop=loop)

        def scanned(*args):
            for device in monitor.parsed_devices:
                if not audio_device or device.internal_name == audio_device:
                    audio_src: Gst.Element = device.element_factory()
                    break
            else:
                if audio_device:
                    critical(_('Exiting: audio device not found'))
                else:
                    critical(_('Exiting: no audio devices found!'))
                exit(1)

            info(_('Using device %s'.replace('%s', device.internal_name)))

            caps = Gst.Caps.from_string(
                'audio/x-raw, format=S16LE, channels=1, rate=16000, layout=interleaved'
            )

            global pipeline
            pipeline = Gst.Pipeline()

            audioconvert = Gst.ElementFactory.make('audioconvert', 'convert')
            audioresample = Gst.ElementFactory.make(
                'audioresample', 'resample'
            )

            sink = Gst.ElementFactory.make('appsink', 'sink')
            sink.set_property('emit-signals', True)

            def on_buffer(sink: Gst.AppSink):
                sample = sink.emit('pull-sample')
                buf = sample.get_buffer()
                caps = sample.get_caps()
                data = buf.extract_dup(0, GObject.G_MAXSIZE)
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
                return False

            sink.connect('new-sample', on_buffer)

            pipeline.add(audio_src)
            pipeline.add(audioconvert)
            pipeline.add(audioresample)
            pipeline.add(sink)

            assert audio_src.link(audioconvert)
            assert audioconvert.link(audioresample)
            assert audioresample.link_filtered(sink, caps)

            pipeline.set_state(Gst.State.PLAYING)

            def struct_to_dict(
                struct: Gst.Structure,
            ) -> tuple[str, dict[str, str]]:
                output = {}

                def foreach_proc(k, v) -> bool:
                    output[k.as_str()] = v if isinstance(v, str) else repr(v)
                    return True

                struct.foreach_id_str(foreach_proc)
                return struct.get_name(), output

            def on_message(bus: Gst.Bus, message: Gst.Message):
                info(
                    'ℹ️ pipeline.on_message called: type=%r src=%r struct=%r details=%r',
                    message.type,
                    message.src,
                    struct_to_dict(message.get_structure())
                    if message.get_structure()
                    else None,
                    struct_to_dict(message.get_details())
                    if message.get_details()
                    else None,
                )

            bus = pipeline.get_bus()
            bus.add_signal_watch()
            bus.connect('message', on_message)

        monitor.initial_scan.connect(scanned)

        return GLib.SOURCE_REMOVE

    GLib.idle_add(g_main)
    loop.run()


@songrec.command()
@click.pass_context
def gui(ctx):
    pass  # XX WIP =)


if __name__ == '__main__':
    songrec()
