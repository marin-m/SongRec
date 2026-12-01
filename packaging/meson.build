share = get_option('datadir')

subdir('freedesktop')

install_subdir('icons', install_dir: share)

if get_option('manpages').enabled()
    subdir('xtask-mangen')
endif

# meson.add_dist_script('meson-helper/meson-dist-vendor.sh')

