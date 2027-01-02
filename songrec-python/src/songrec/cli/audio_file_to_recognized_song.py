#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
from json import dumps
import click

from songrec.fingerprinting.communication import recognize_song_from_signature
from songrec.fingerprinting.signature_format import DecodedMessage
from songrec.fingerprinting.algorithm import SignatureGenerator
from songrec.cli.songrec import songrec as main


@main.command(
    short_help=_(
        'Generate a Shazam fingerprint from a '
        + "sound file, perform song recognition towards Shazam's servers and "
        + 'print obtained information to the standard output.'
    )
)
@click.argument(
    'input_file',
    help=_('The .WAV or .MP3 file to recognize.'),
)
def audio_file_to_recognized_song(input_file: str):

    signature: DecodedMessage = SignatureGenerator.make_signature_from_file(
        input_file
    )

    results = recognize_song_from_signature(signature)

    print(dumps(results, indent=4, ensure_ascii=False))
