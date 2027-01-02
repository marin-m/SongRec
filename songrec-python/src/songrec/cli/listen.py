#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
import click

from songrec.cli_main import CLIApplication, CLIOutputType
from songrec.cli.songrec import songrec as main


@main.command(
    short_help=_(
        'Run as a command-line program listening the '
        + 'microphone and printing recognized songs to stdout, '
        + 'exposing current song info via MPRIS'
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
@click.option(
    '-j',
    '--json',
    help=_('Enable printing full song info in JSON'),
    is_flag=True,
)
@click.option(
    '-c',
    '--csv',
    help=_('Enable printing full song info in the CSV format'),
    is_flag=True,
)
@click.option(
    '--disable-mpris',
    help=_('Disable MPRIS support'),
    is_flag=True,
)
def listen(
    list_devices: bool,
    audio_device: str | None,
    request_interval: int,
    json: bool,
    csv: bool,
    disable_mpris: bool,
):
    if json:
        output_type = CLIOutputType.json
    elif csv:
        output_type = CLIOutputType.csv
    else:
        output_type = CLIOutputType.song_name

    CLIApplication(
        enable_mpris=not disable_mpris,
        list_devices=list_devices,
        recognize_once=False,
        audio_device=audio_device,
        request_interval=request_interval,
        input_file=None,
        output_type=output_type,
    )
