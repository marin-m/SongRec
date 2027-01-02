#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
from json import dumps
import click

from songrec.fingerprinting.communication import recognize_song_from_signature
from songrec.fingerprinting.signature_format import DecodedMessage
from songrec.cli.songrec import songrec as main


@main.command(
    short_help=_(
        'Take a data-URI Shazam fingerprint, '
        + "perform song recognition towards Shazam's servers and print obtained "
        + 'information to the standard output'
    )
)
@click.argument(
    'fingerprint',
    help=_('The data-URI Shazam fingerprint to recognize.'),
)
def fingerprint_to_recognized_song(fingerprint: str):

    message = DecodedMessage.decode_from_uri(fingerprint)

    print(
        dumps(
            recognize_song_from_signature(message),
            indent=4,
            ensure_ascii=False,
        )
    )
