#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
import click

from songrec.fingerprinting.signature_format import DecodedMessage
from songrec.fingerprinting.algorithm import SignatureGenerator
from songrec.cli.songrec import songrec as main


@main.command(
    short_help=_(
        'Generate a Shazam fingerprint from a '
        + 'sound file, and print it to the standard output.'
    )
)
@click.argument(
    'input_file',
    help=_('The .WAV or .MP3 file to generate an audio fingerprint for.'),
)
def audio_file_to_fingerprint(input_file: str):
    signature: DecodedMessage = SignatureGenerator.make_signature_from_file(
        input_file
    )

    print(signature.encode_to_uri())
