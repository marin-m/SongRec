#!/usr/bin/env python3
from songrec.utils.logging_central import LoggingCentral

from gettext import gettext as _, pgettext as C_
from click_default_group import DefaultGroup
import click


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
-vvv: Set the log level to TRACE"""),
)
@click.pass_context
def songrec(ctx, verbose):
    LoggingCentral(debug_mode=True)

    print('Verbosity level:', verbose)
    click.echo(f'I am about to invoke {ctx.invoked_subcommand}')
    pass  # XX WIP =)


@songrec.command()
def gui():
    pass  # XX WIP =)


if __name__ == '__main__':
    songrec()
