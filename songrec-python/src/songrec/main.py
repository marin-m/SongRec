#!/usr/bin/env python3
from songrec.utils.logging_central import LoggingCentral

from gettext import gettext as _, pgettext as C_
from click_default_group import DefaultGroup
from dataclasses import dataclass
import click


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

    LoggingCentral(verbose)

    pass  # XX WIP =)


@songrec.command()
def microphone_to_recognized_song(ctx):
    print('WIP')


@songrec.command()
def gui(ctx):
    pass  # XX WIP =)


if __name__ == '__main__':
    songrec()
