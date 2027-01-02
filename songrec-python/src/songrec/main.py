#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
from os.path import dirname, realpath
from sys import path
import click

SCRIPT_DIR = dirname(realpath(__file__))
SRC_DIR = dirname(realpath(SCRIPT_DIR))

path.append(SRC_DIR)


# Register click commands

from songrec.cli.songrec import songrec as main
import songrec.cli.microphone_to_recognized_song


@main.command()
@click.pass_context
def gui(ctx):
    pass  # XX WIP =)


if __name__ == '__main__':
    main()
