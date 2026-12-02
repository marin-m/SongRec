fn main() {
    // Lint source code

    std::process::Command::new("cargo").arg("fmt").status().ok();
}
