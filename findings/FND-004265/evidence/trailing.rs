// A valid signature followed by extra bytes must be rejected on both paths.
use shrincs::*;

fn vectors() -> ([u8; 48], Vec<u8>, Vec<u8>, Vec<u8>) {
    let mut lines = include_str!("vectors/shrincs.txt").lines();
    let pk = hex::decode(lines.next().unwrap().split(' ').nth(2).unwrap()).unwrap().try_into().unwrap();
    let sigs: Vec<Vec<&str>> = lines.map(|l| l.split(' ').collect()).collect();
    (pk, hex::decode(sigs[0][1]).unwrap(), hex::decode(sigs[0][3]).unwrap(), hex::decode(sigs[2][3]).unwrap())
}

#[test]
fn stateful_signature_with_trailing_bytes_is_rejected() {
    let (pk, msg, sf, _) = vectors();
    assert_eq!(verify(&msg, &sf, b"", &pk), Ok(()));
    for extra in [1usize, 15, 16] {
        let mut longer = sf.clone();
        longer.extend(std::iter::repeat(0u8).take(extra));
        assert_eq!(verify(&msg, &longer, b"", &pk), Err(Error::Length), "{extra} trailing bytes");
    }
}

#[test]
fn stateless_signature_with_trailing_bytes_is_rejected() {
    let (pk, _, _, sl) = vectors();
    assert_eq!(verify(b"stateless", &sl, b"ctx", &pk), Ok(()));
    let mut longer = sl.clone();
    longer.push(0);
    assert_eq!(verify(b"stateless", &longer, b"ctx", &pk), Err(Error::Length));
}
