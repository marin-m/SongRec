#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
from json import dumps
import click

from songrec.fingerprinting.signature_format import DecodedMessage
from songrec.cli.songrec import songrec as main


@main.command(
    short_help=_(
        'Convert a data-URI Shazam fingerprint '
        + 'into readable JSON, written to the standard output.'
    )
)
@click.argument(
    'fingerprint',
    help=_('The data-URI Shazam fingerprint to convert into readable JSON.'),
)
def fingerprint_to_json(fingerprint: str):

    message = DecodedMessage.decode_from_uri(fingerprint)

    print(dumps(message.encode_to_json(), indent=4))
