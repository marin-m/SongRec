cargo_bin = find_program('cargo')

bindir = get_option('bindir')

cargo_env = {
  'CARGO_HOME': meson.project_build_root() / 'cargo',
  'LOCALEDIR': get_option('prefix') / get_option('localedir'),
  'RUST_BACKTRACE': 'full'
}

target_dir = meson.project_build_root() / 'target'
linguas_path = meson.project_source_root() / 'translations' / 'po' / 'LINGUAS'
manifest = meson.project_source_root() / 'packaging' / 'xtask-mangen' / 'Cargo.toml'
share = get_option('datadir')

options = []
if get_option('gui').enabled()
    options += ['gui']
endif

feature_list = ','.join(options)

cargo_options = [
  '--target-dir', target_dir,
  '--release',
  '--manifest-path', manifest,
  '--no-default-features',
  '--features', feature_list
]

manpages = [
    'songrec.1',
    'songrec-audio-file-to-fingerprint.1',
    'songrec-audio-file-to-recognized-song.1',
    'songrec-fingerprint-to-recognized-song.1',
    'songrec-gui.1',
    'songrec-gui-norecording.1',
    'songrec-listen.1',
    'songrec-microphone-to-recognized-song.1',
    'songrec-recognize.1'
]

custom_target(
    'xtask-mangen',
    build_by_default: true,
    build_always_stale: true,
    output: manpages,
    console: true,
    env: cargo_env + {'LANGUAGE': 'en'},
    command: [
        cargo_bin,
        'run',
        cargo_options,
        '--',
        '@OUTDIR@'
    ],
    install: true,
    install_dir: share / 'man' / 'man1'
)

fs = import('fs')

# Read the LINGUAS file, trim trailing whitespace, and split on spaces/newlines
linguas = fs.read(linguas_path).strip().split()

foreach lang : linguas
    custom_target(
        'xtask-mangen-' + lang,
        build_by_default: true,
        build_always_stale: true,
        build_subdir: lang,
        output: manpages,
        console: true,
        env: cargo_env + {'LANGUAGE': lang},
        command: [
            cargo_bin,
            'run',
            cargo_options,
            '--',
            '@OUTDIR@'
        ],
        install: true,
        install_dir: share / 'man' / lang / 'man1'
    )
endforeach
