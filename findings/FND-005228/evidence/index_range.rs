//! signature_kind must refuse a stateful signature whose leaf index does not fit its depth.
//! Each buffer has the exact length its indicator byte implies; only the leaf index is out of range.

use bdk_shrincs::{signature_kind, signature_len_from_indicator, SignatureKind, FXMSS_HEIGHT};

const N: usize = 16;

fn with_index(depth: u8, index: u64) -> Vec<u8> {
    let indicator = FXMSS_HEIGHT - depth;
    let mut sig = vec![0u8; signature_len_from_indicator(indicator)];
    sig[0] = indicator;
    let size = (depth.min(64) as usize).div_ceil(8);
    sig[1 + N..1 + N + size].copy_from_slice(&index.to_be_bytes()[8 - size..]);
    sig
}

#[test]
fn out_of_range_leaf_indexes_are_refused() {
    for depth in [1u8, 2, 7, 9, 15, 16, 33, 63] {
        let last = (1u64 << depth) - 1;
        assert_eq!(
            signature_kind(&with_index(depth, last)),
            Some(SignatureKind::Stateful { leaf_height: FXMSS_HEIGHT - depth, leaf_index: last }),
            "depth {depth}, index {last}"
        );
        let width = 8 * (depth as u32).div_ceil(8);
        let largest = if width == 64 { u64::MAX } else { (1u64 << width) - 1 };
        // An index above the depth fits the encoding only when the depth is not a multiple of 8.
        for index in [last + 1, largest].into_iter().filter(|&i| i > last && i <= largest) {
            assert_eq!(signature_kind(&with_index(depth, index)), None, "depth {depth}, index {index}");
        }
    }
}
