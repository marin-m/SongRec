#!/usr/bin/env python3
from songrec.acquisition.monitor_devices import AudioDeviceMonitor
from songrec.utils.logging_central import LoggingCentral

from gettext import gettext as _, pgettext as C_
from click_default_group import DefaultGroup
from logging import critical, info
from dataclasses import dataclass
from sys import argv
import click

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GLib, Gst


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
