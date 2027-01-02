use pyo3::prelude::*;

pub(crate) mod algorithm;
pub(crate) mod hanning;
pub(crate) mod signature_format;

/// A Python module implemented in Rust.
#[pymodule]
mod songrec_native {
    #[pymodule_export]
    use super::algorithm::NativeSignatureGenerator;
}
