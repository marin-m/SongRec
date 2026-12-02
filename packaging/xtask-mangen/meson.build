cargo_bin = find_program('cargo')

linguas_path = meson.project_source_root() / 'translations' / 'po' / 'LINGUAS'
share = get_option('datadir')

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
    depends: cargo_build,
    output: manpages,
    console: true,
    env: cargo_env + {'LANGUAGE': 'en'},
    command: [
        cargo_bin,
        'xtask-mangen',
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
        depends: cargo_build,
        build_subdir: lang,
        output: manpages,
        console: true,
        env: cargo_env + {'LANGUAGE': lang},
        command: [
            cargo_bin,
            'xtask-mangen',
            cargo_options,
            '--',
            '@OUTDIR@'
        ],
        install: true,
        install_dir: share / 'man' / lang / 'man1'
    )
endforeach
