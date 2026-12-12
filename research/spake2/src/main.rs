// Test driver only. Deterministic constructors are confined to public RFC cases.
use pakery_core::crypto::CpaceGroup;
use pakery_crypto::{P256Group, Spake2P256};
use pakery_spake2::{PartyA, PartyB};
use std::io::{self, BufRead, Write};

type A = PartyA<Spake2P256>;
type B = PartyB<Spake2P256>;

fn scalar(s: &str) -> <P256Group as CpaceGroup>::Scalar {
    let mut wide = [0u8; 64];
    hex::decode_to_slice(s, &mut wide[32..]).unwrap();
    P256Group::scalar_from_wide_bytes(&wide).unwrap()
}
fn vectors() {
    let mut count = 0;
    for l in io::stdin().lock().lines() {
        let line = l.unwrap();
        let f: Vec<_> = line.split('|').collect();
        assert_eq!(f.len(), 10);
        let (a, b) = (f[0].as_bytes(), f[1].as_bytes());
        let w = scalar(f[2]);
        let (pa, sa) = A::start_with_scalar(&w, &scalar(f[3]), a, b, &[]).unwrap();
        let (pb, sb) = B::start_with_scalar(&w, &scalar(f[4]), a, b, &[]).unwrap();
        assert_eq!(hex::encode(&pa), f[5]);
        assert_eq!(hex::encode(&pb), f[6]);
        let oa = sa.finish(&pb).unwrap();
        let ob = sb.finish(&pa).unwrap();
        assert_eq!(hex::encode(&oa.confirmation_mac), f[8]);
        assert_eq!(hex::encode(&ob.confirmation_mac), f[9]);
        oa.verify_peer_confirmation(&ob.confirmation_mac).unwrap();
        ob.verify_peer_confirmation(&oa.confirmation_mac).unwrap();
        for o in [&oa, &ob] {
            assert_eq!(hex::encode(o.session_key.as_bytes()), f[7]);
        }
        count += 1;
    }
    assert_eq!(count, 4);
    println!(
        "Rust: four Appendix B cases match both shares, both confirmations and both session keys"
    );
}

fn read() -> Vec<u8> {
    let mut line = String::new();
    io::stdin().read_line(&mut line).unwrap();
    hex::decode(line.trim()).unwrap()
}
fn send(value: &[u8]) {
    println!("{}", hex::encode(value));
    io::stdout().flush().unwrap();
}
fn main() {
    let role = std::env::args().nth(1).unwrap();
    if role == "vectors" {
        return vectors();
    }
    // Test-only IPC with a separate Go implementation, no network or real accounts.
    let w = scalar(&hex::encode(read()));
    let (a, b, aad) = (read(), read(), read());
    let mut rng = rand_core::UnwrapErr(getrandom::SysRng);
    let output = if role == "A" {
        let (pa, state) = A::start(&w, &a, &b, &aad, &mut rng).unwrap();
        send(&pa);
        let o = state.finish(&read()).unwrap();
        send(&o.confirmation_mac);
        o
    } else {
        assert_eq!(role, "B");
        let pa = read();
        let (pb, state) = B::start(&w, &a, &b, &aad, &mut rng).unwrap();
        send(&pb);
        state.finish(&pa).unwrap()
    };
    if output.verify_peer_confirmation(&read()).is_err() {
        println!("declined");
        return;
    }
    if role == "B" {
        send(&output.confirmation_mac)
    }
    let matched = read() == output.session_key.as_bytes();
    assert!(matched);
    println!("confirmed");
}
