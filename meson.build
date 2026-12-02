project(
    'songrec',
    'rust',
    version: run_command(
        find_program(
            meson.project_source_root() /
            'packaging' /
            'meson-helper' /
            'meson-cargo-manifest.py'
        ),
        'package',
        'version',
        check: true,
    ).stdout(),
    meson_version: '>=1.10',
)

gnome = import('gnome')
fs = import('fs')

##################
## DEPENDENCIES ##
##################

dependency('gtk4', version: '>= 4.14')
dependency('libadwaita-1', version: '>= 1.8')
dependency('libsoup-3.0', version: '>= 3.4')

if host_machine.system() == 'linux'
    get_option('pipewire').enable_auto_if(
        dependency(
            'libpipewire-0.3',
            required: get_option('pipewire')
        ).found()
    )
    dependency('alsa')
    dependency('dbus-1')
    dependency('libpulse')
endif

############
## SOURCE ##
############

cargo_bin = find_program('cargo')

bindir = get_option('bindir')

cargo_env = {
  'CARGO_HOME': meson.project_build_root() / 'cargo',
  'LOCALEDIR': get_option('prefix') / get_option('localedir'),
  'RUST_BACKTRACE': 'full'
}

if host_machine.system() == 'darwin'
    brew = find_program('brew', required: false)
    if brew.found()
        brew_prefix = run_command('brew', '--prefix', check: true).stdout().strip()
    else
        brew_prefix = false
    endif
    macports_prefix = '/opt/local'
    if brew_prefix and fs.is_dir(brew_prefix + '/opt/gettext')
        cargo_env += {'GETTEXT_DIR': brew_prefix + '/opt/gettext'}
    else if fs.is_dir(macports_prefix)
        cargo_env += {'GETTEXT_DIR': macports_prefix}
    else
        warning('Please install `gettext` through Homebrew to enable app localization')
    endif
endif

target_dir = meson.project_build_root() / 'target'
manifest = meson.project_source_root() / 'Cargo.toml'

options = []
if get_option('gui').enabled()
    options += ['gui']
endif
if get_option('ffmpeg').enabled()
    options += ['ffmpeg']
endif
if host_machine.system() == 'linux'
    options += ['pulse', 'mpris']
    if get_option('pipewire').enabled()
        options += ['pipewire']
    endif
endif

feature_list = ','.join(options)

cargo_options = [
  '--target-dir', target_dir,
  '--release',
  '--manifest-path', manifest,
  '--no-default-features',
  '--features', feature_list
]

cargo_build = custom_target(
    'cargo-build',
    build_subdir: 'target' / 'release',
    output: ['songrec', 'xtask-mangen'],
    install: true,
    install_dir: [bindir, false],
    depfile: '@OUTPUT@.d',
    console: true,
    env: cargo_env,
    command: [
        cargo_bin,
        'build',
        cargo_options,
    ],
)

test(
    'cargo-test',
    cargo_bin,
    args: [
        'test',
        cargo_options,
    ],
    protocol: 'rust',
    env: cargo_env,
    is_parallel: false,
    timeout: 1800,
)


###############
## RESOURCES ##
###############

subdir('songrec' / 'assets' / 'freedesktop')

install_subdir('songrec' / 'assets' / 'icons', install_dir: share)

if get_option('manpages').enabled()
    subdir('packaging' / 'xtask-mangen')
endif

install_subdir(
    'translations' / 'locale',
    install_dir: get_option('localedir'),
    strip_directory: true
)

# meson.add_dist_script('meson-helper/meson-dist-vendor.sh')

gnome.post_install()

