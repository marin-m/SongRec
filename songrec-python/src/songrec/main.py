#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
from os.path import dirname, realpath
from gi.repository import GLib
from functools import partial
from sys import path
import click

SCRIPT_DIR = dirname(realpath(__file__))
SRC_DIR = dirname(realpath(SCRIPT_DIR))

path.append(SRC_DIR)


# Register click commands

from songrec.cli.songrec import songrec as main

import songrec.cli.listen
import songrec.cli.recognize

import songrec.cli.long.audio_file_to_fingerprint
import songrec.cli.long.audio_file_to_recognized_song
import songrec.cli.long.fingerprint_to_recognized_song
import songrec.cli.long.fingerprint_to_json
import songrec.cli.long.microphone_to_recognized_song


@main.command(short_help=_('The default action. Display a GUI.'))
@click.pass_context
def gui(ctx):
    GLib.set_prgname('re.fossplant.songrec')

    from songrec.gui.app import MainApplication

    app = MainApplication(
        ctx.obj.logging_central,
        application_id='re.fossplant.songrec',
    )

    app.run()
    pass  # XX WIP =)


main = partial(main, max_content_width=1024)

if __name__ == '__main__':
    main()
