mod internationalization;

use clap::{Arg, ArgAction, Command, Parser, command};
use gettextrs::gettext;

use crate::internationalization::setup_internationalization;

#[derive(Parser)]
struct MangenArgs {
    output_dir: String,
}

// The below is copied from src/main.rs

macro_rules! base_app {
    () => {
        command!("songrec")
        .about(gettext("An open-source Shazam client for Linux, written in Rust."))
        .author("Marin M. - Fossplant.re")

        .arg(
            Arg::new("verbose")
            .short('v')
            .long("verbose")
            .action(ArgAction::Count)
            .help(gettext("-v: Set the log level to DEBUG instead of INFO for SongRec-related messages\n\
-vv: Set the log level to DEBUG for SongRec-related messages and INFO for library-related messages\n\
-vvv: Set the log level to TRACE"))
        )
        .subcommand(
            Command::new("listen")
            .about(gettext("Run as a command-line program listening the microphone and printing recognized songs to stdout, exposing current song info via MPRIS"))
            .arg(
                Arg::new("list-devices")
                .short('l')
                .long("list-devices")
                .action(ArgAction::SetTrue)
                .help(gettext("List available audio devices and quit"))
            )
            .arg(
                Arg::new("audio-device")
                .short('d')
                .long("audio-device")
                .help(gettext("Specify the audio device to use"))
            )
            .arg(
                Arg::new("request-interval")
                .short('i')
                .long("request-interval")
                .default_value("10")
                .value_parser(clap::value_parser!(u64))
                .help(gettext("Shazam interval between requests in seconds (increase if you are rate-limited)"))
            )
            .arg(
                Arg::new("json")
                .short('j')
                .long("json")
                .conflicts_with("csv")
                .action(ArgAction::SetTrue)
                .help(gettext("Enable printing full song info in JSON"))
            )
            .arg(
                Arg::new("csv")
                .short('c')
                .long("csv")
                .action(ArgAction::SetTrue)
                .help(gettext("Enable printing full song info in the CSV format"))
            )
            .arg(
                Arg::new("disable-mpris")
                .long("disable-mpris")
                .action(ArgAction::SetTrue)
                .help(gettext("Disable MPRIS support"))
            )
        )
        .subcommand(
            Command::new("recognize")
            .about(gettext("Recognize one song from a sound file or microphone and print its info."))
            .arg(
                Arg::new("list-devices")
                .short('l')
                .long("list-devices")
                .action(ArgAction::SetTrue)
                .help(gettext("List available audio devices and quit"))
            )
            .arg(
                Arg::new("audio-device")
                .short('d')
                .long("audio-device")
                .action(ArgAction::Set)
                .help(gettext("Specify the audio device to use"))
            )
            .arg(
                Arg::new("request-interval")
                .short('i')
                .long("request-interval")
                .default_value("10")
                .value_parser(clap::value_parser!(u64))
                .help(gettext("Shazam interval between requests in seconds (increase if you are rate-limited)"))
            )
            .arg(
                Arg::new("json")
                .short('j')
                .long("json")
                .conflicts_with("csv")
                .action(ArgAction::SetTrue)
                .help(gettext("Enable printing full song info in JSON"))
            )
            .arg(
                Arg::new("csv")
                .short('c')
                .long("csv")
                .action(ArgAction::SetTrue)
                .help(gettext("Enable printing full song info in the CSV format"))
            )
            .arg(
                Arg::new("input_file")
                .required(false)
                .help(gettext("Recognize a file instead of using mic input"))
            )
        )
        .subcommand(
            Command::new("audio-file-to-recognized-song")
            .about(gettext("Generate a Shazam fingerprint from a sound file, perform song recognition towards Shazam's servers and print obtained information to the standard output."))
            .arg(
                Arg::new("input_file")
                .required(true)
                .help(gettext("The audio file to recognize."))
            )
        )
        .subcommand(
            Command::new("microphone-to-recognized-song")
            .about(gettext("Recognize a currently playing song using the microphone and print obtained information to the standard output"))
            .arg(
                Arg::new("list-devices")
                .short('l')
                .long("list-devices")
                .action(ArgAction::SetTrue)
                .help(gettext("List available audio devices and quit"))
            )
            .arg(
                Arg::new("audio-device")
                .short('d')
                .long("audio-device")
                .help(gettext("Specify the audio device to use"))
            )
            .arg(
                Arg::new("request-interval")
                .short('i')
                .long("request-interval")
                .default_value("10")
                .value_parser(clap::value_parser!(u64))
                .help(gettext("Shazam interval between requests in seconds (increase if you are rate-limited)"))
            )
        )
        .subcommand(
            Command::new("audio-file-to-fingerprint")
            .about(gettext("Generate a Shazam fingerprint from a sound file, and print it to the standard output."))
            .arg(
                Arg::new("input_file")
                .required(true)
                .help(gettext("The .WAV or .MP3 file to generate an audio fingerprint for."))
            )
        )
        .subcommand(
            Command::new("fingerprint-to-recognized-song")
            .about(gettext("Take a data-URI Shazam fingerprint, perform song recognition towards Shazam's servers and print obtained information to the standard output."))
            .arg(
                Arg::new("fingerprint")
                .required(true)
                .help(gettext("The data-URI Shazam fingerprint to recognize."))
            )
        )
    };
}

#[cfg(feature = "gui")]
macro_rules! gui_app {
    () => {
        base_app!()
        .subcommand(
            Command::new("gui")
            .about(gettext("The default action. Display a GUI."))
            .arg(
                Arg::new("input_file")
                .required(false)
                .help(gettext("An optional audio file to recognize on the launch of the application."))
            )
            .arg(
                Arg::new("disable-mpris")
                .long("disable-mpris")
                .action(ArgAction::SetTrue)
                .help(gettext("Disable MPRIS support"))
            )
            .arg(
                Arg::new("disable-pipewire")
                .long("disable-pipewire")
                .action(ArgAction::SetTrue)
                .help(gettext("Disable PipeWire native support"))
            )
        )
        .subcommand(
            Command::new("gui-norecording")
            .about(gettext("Launch the GUI, but don't recognize audio through the microphone as soon as it is launched (rather than expecting the user to click on a button)."))
            .arg(
                Arg::new("input_file")
                .required(false)
                .help(gettext("An optional audio file to recognize on the launch of the application."))
            )
            .arg(
                Arg::new("disable-mpris")
                .long("disable-mpris")
                .action(ArgAction::SetTrue)
                .help(gettext("Disable MPRIS support"))
            )
            .arg(
                Arg::new("disable-pipewire")
                .long("disable-pipewire")
                .action(ArgAction::SetTrue)
                .help(gettext("Disable PipeWire native support"))
            )
        )
    };
}

#[cfg(feature = "gui")]
macro_rules! app {
    () => {
        gui_app!()
    };
}

#[cfg(not(feature = "gui"))]
macro_rules! app {
    () => {
        base_app!()
    };
}

fn main() {
    eprintln!(
        "Using translation files at: {:?}",
        setup_internationalization()
    );

    let args = MangenArgs::parse();

    // Generate manpages

    std::fs::create_dir_all(&args.output_dir).unwrap();

    clap_mangen::generate_to(app!(), args.output_dir).unwrap();
}
