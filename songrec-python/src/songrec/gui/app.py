#!/usr/bin/env python3

from gettext import gettext as _, pgettext as C_
from signal import SIGHUP, SIGINT, SIGTERM
from traceback import format_exception
from logging import error, critical

import sys

# Register resources
import songrec.gui.gresource

from songrec.utils.logging_central import LoggingCentral
from songrec.gui.main_window import MainWindow

import gi

gi.require_version('Adw', '1')
gi.require_version('Gtk', '4.0')

from gi.repository import Adw, Gtk, Gdk, GLibUnix, GLib


class MainApplication(Adw.Application):
    window: MainWindow = None
    logging_central: LoggingCentral

    def __init__(self, logging_central, **kwargs):
        self.logging_central = logging_central

        self.setup_error_handling()

        # debug('Initializing app...')

        icon_theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
        icon_theme.add_resource_path('/re/fossplant/songrec/')

        # theme = Gtk.CssProvider.new()
        # theme.load_from_resource('/re/fossplant/songrec/style.css')

        self.setup_signal_handling()

        super().__init__(**kwargs)

        self.connect('startup', self.on_startup)
        self.connect('activate', self.on_activate)

    def setup_signal_handling(self):

        def signal_handler(signal_id):
            critical(
                C_('UNIX signal handling', 'Caught %s, sunsetting') % signal_id
            )
            self.release()

            return GLib.SOURCE_CONTINUE

        GLibUnix.signal_add(
            GLib.PRIORITY_HIGH, SIGHUP, signal_handler, 'SIGHUP'
        )
        GLibUnix.signal_add(
            GLib.PRIORITY_HIGH, SIGINT, signal_handler, 'SIGINT'
        )
        GLibUnix.signal_add(
            GLib.PRIORITY_HIGH, SIGTERM, signal_handler, 'SIGTERM'
        )

    def setup_error_handling(self):
        # Generic error handler for non-bubbled exceptions raised in GLib callbacks
        # "This works because exception hooks are called in PyErr_Print."
        # Cf. https://gitlab.gnome.org/GNOME/pygobject/-/blob/3.48.2/tests/test_generictreemodel.py#L335

        def error_handler(exctype, value, traceback):
            tb_string = ''.join(
                format_exception(exctype, value, traceback)
            ).rstrip()

            error(_('Caught Python exception:') + ' \n' + tb_string)

            window = self.get_active_window() or self.window
            if window:
                window.alert_popup(
                    '⚠️ ' + _('Caught Python exception'), tb_string
                )

        sys.excepthook = error_handler

    def on_startup(self, app, *args):
        self.window = MainWindow(self)

        self.window.present()

    def on_activate(self, app):
        self.window.present()
