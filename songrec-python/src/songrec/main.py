#!/usr/bin/env python3
from gettext import gettext as _, pgettext as C_
from click_default_group import DefaultGroup
from os.path import dirname, realpath
from sys import argv, path
import click

import gi

gi.require_version('Gst', '1.0')

from gi.repository import GLib, GObject, Gst

SCRIPT_DIR = dirname(realpath(__file__))
SRC_DIR = dirname(realpath(SCRIPT_DIR))

path.append(SRC_DIR)

from songrec.utils.logging_central import LoggingCentral
from logging import critical, info

from songrec.cli_main import CLIApplication, CLIOutputType


class MainContext:
    verbosity_level: int

    def __init__(self, verbosity_level: int):
        self.verbosity_level = verbosity_level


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
-vvv: Set the log level TRACE for SongRec-related messages and DEBUG for all libraries"""),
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
    CLIApplication(
        enable_mpris=False,
        list_devices=list_devices,
        recognize_once=True,
        audio_device=audio_device,
        request_interval=request_interval,
        input_file=None,
        output_type=CLIOutputType.json,
    )


@songrec.command()
@click.pass_context
def gui(ctx):
    pass  # XX WIP =)


if __name__ == '__main__':
    songrec()
