use gettextrs::{LocaleCategory, bind_textdomain_codeset, bindtextdomain, setlocale, textdomain};
use std::path::{Path, PathBuf};

/// Set up the translation/internationalization part
pub fn setup_internationalization() -> Option<PathBuf> {
    // Paths are kept as `Path`: the directory of SongRec may not be UTF-8
    let translations_path = std::env::current_exe()
        .ok()
        .and_then(|current_exe| find_translations_directory(&current_exe));

    if let Some(ref translations_path) = translations_path
        && let Err(error) = bindtextdomain("songrec", translations_path.clone())
    {
        eprintln!("Failed to run bindtextdomain: {:?}", error);
    }

    if let Err(error) = textdomain("songrec") {
        eprintln!("Failed to run textdomain: {:?}", error);
    }
    if let Err(error) = bind_textdomain_codeset("songrec", "UTF-8") {
        eprintln!("Failed to run bind_textdomain_codeset: {:?}", error);
    }

    unsafe {
        setlocale(LocaleCategory::LcAll, "");
    }

    translations_path
}

/// The first existing translations directory for the binary at CURRENT_EXE
fn find_translations_directory(current_exe: &Path) -> Option<PathBuf> {
    translations_directory_candidates(current_exe)
        .into_iter()
        .find(|path| path.is_dir())
}

/// Where translations are looked for, in order:
/// - "../.." (assuming that the binary is in something
///   like "target/release" or "target/debug" from the root
///   of the source tree)
/// - "../../.." (assuming an extra layer of indirection
///   in case of `meson build`)
/// - "../../../.." (assuming we lie in "packaging/xtask-mangen/target/debug")
fn translations_directory_candidates(current_exe: &Path) -> Vec<PathBuf> {
    let Some(binary_dir) = current_exe.parent() else {
        return Vec::new();
    };
    let mut candidates = vec![];
    if let Some(source_root) = binary_dir.parent().and_then(Path::parent) {
        candidates.push(source_root.join("translations").join("locale"));
    }
    if let Some(source_root) = binary_dir
        .parent()
        .and_then(Path::parent)
        .and_then(Path::parent)
    {
        candidates.push(source_root.join("translations").join("locale"));
    }
    if let Some(source_root) = binary_dir
        .parent()
        .and_then(Path::parent)
        .and_then(Path::parent)
        .and_then(Path::parent)
    {
        candidates.push(source_root.join("translations").join("locale"));
    }
    candidates
}
