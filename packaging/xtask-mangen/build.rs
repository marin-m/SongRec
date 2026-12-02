fn main() {
    // Lint source code

    #[cfg(unix)]
    std::process::Command::new("cargo").arg("fmt").status().ok();
}
