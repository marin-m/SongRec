#!/usr/bin/env python3

from songrec.utils.logging_central import LoggingCentral

from gettext import gettext as _, pgettext as C_
from click_default_group import DefaultGroup
from sys import argv
import click

import gi

gi.require_version('Gst', '1.0')

from gi.repository import Gst


class ArgsContext:
    logging_central: LoggingCentral


@click.group(
    cls=DefaultGroup,
    help=_('An open-source Shazam client, designed for Linux.'),
    default='gui',
    default_if_no_args=True,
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
    Gst.init(argv)
    ctx.obj = ArgsContext()
    ctx.obj.logging_central = LoggingCentral(verbose)


@songrec.group(help=_('Advanced operations'))
def advanced():
    pass
