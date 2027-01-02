#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
import click

from songrec.cli_main import CLIApplication, CLIOutputType
from songrec.cli.songrec import songrec as main


@main.command(
    short_help=_(
        'Recognize a currently playing song using '
        + 'the microphone and print obtained information '
        + 'to the standard output'
    )
)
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
        'Shazam interval between requests in seconds, by '
        + 'default 10 (increase if you are rate-limited)'
    ),
    type=click.IntRange(1),
    default=10,
)
def microphone_to_recognized_song(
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
