---
id: "PIN-EXT-ext-s2n-bignum-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): awslabs/s2n-bignum HOL Light verified P-521 assembly"
summary: "HOL Light formally verified x86_64 and ARM64 P-521 field, scalar, and Jacobian point assembly in awslabs/s2n-bignum at 662afc22c16f."
key: "ext-s2n-bignum-p521"
baseline: "EXT"
role: "Formally verified (HOL Light) x86_64/ARM64 assembly reference for NIST P-521"
lane: "as-deployed"
repo: "awslabs/s2n-bignum"
branch: "main"
commit: "662afc22c16f59e8c75d58b126958dc07be496a3"
object_format: "sha1"
paths:
  "LICENSE": "7a5168f979da29652127a9442074eb54958757c6"
  "arm/p521/Makefile": "620ff871d4f90554b991825a947e6b6e3602d543"
  "arm/p521/bignum_add_p521.S": "949c0f9b58236041de5a7ed197e7862340e4fb49"
  "arm/p521/bignum_cmul_p521.S": "68d88dfc6740675e94affe780b94802625ade4a5"
  "arm/p521/bignum_deamont_p521.S": "66599c01fcc910c86fc790f0af51e260abc1cead"
  "arm/p521/bignum_demont_p521.S": "7209d3d6dfab998c1fe078242a3d7ec33182ba6d"
  "arm/p521/bignum_double_p521.S": "27e60a69400cdaa1c5830e9c38a1b6ded4e9e5d0"
  "arm/p521/bignum_fromlebytes_p521.S": "a356ec99480c185d6210de1b0ee47b23f8f62593"
  "arm/p521/bignum_half_p521.S": "97e88adcad95a08b8956b9a02ec7387a658f309b"
  "arm/p521/bignum_inv_p521.S": "da76cb71b59b484ac0adc4a57649b3c9bd33909b"
  "arm/p521/bignum_mod_n521_9.S": "446f95766fcbd9b31ff62542db10fa94d5c3f837"
  "arm/p521/bignum_mod_p521_9.S": "9df01608a506ac27050dcb6e40fa6be626250983"
  "arm/p521/bignum_montmul_p521.S": "dd4aabe3e14485359daa50a34319e203e8baf74b"
  "arm/p521/bignum_montmul_p521_alt.S": "8dce747975fc8af7207ff773091f96d5ce565042"
  "arm/p521/bignum_montsqr_p521.S": "6f6c1c8b253f09ce794f9fbaac8a988582ad4498"
  "arm/p521/bignum_montsqr_p521_alt.S": "fa2d9c5b75da5d88b540430227f4511e4d0cb649"
  "arm/p521/bignum_mul_p521.S": "0f3d8512c5099152b4d7f737a3c7b8c549856f6a"
  "arm/p521/bignum_mul_p521_alt.S": "0d6883a39e1154e6bb92624abe40a51f19c03bb5"
  "arm/p521/bignum_neg_p521.S": "8dfb32b64105fe5a05c3d100221d49428da7fe9f"
  "arm/p521/bignum_optneg_p521.S": "27eccb184f7a4329346a6719e4b2a4661502ddfc"
  "arm/p521/bignum_sqr_p521.S": "79a80919a4ffe2416e9c5a067047f20c576aa11f"
  "arm/p521/bignum_sqr_p521_alt.S": "68826c62ffa1a0439a228b6a712ae4ff06ab99ac"
  "arm/p521/bignum_sub_p521.S": "b8fdd096e47b2d25038f37ff1ad621aa463fa9c4"
  "arm/p521/bignum_tolebytes_p521.S": "bd7db3a2fa4d46171cb1231ea0dc61380691afc9"
  "arm/p521/bignum_tomont_p521.S": "d9d7b281bf09a1a1aab0d1124697dfaae84850e5"
  "arm/p521/bignum_triple_p521.S": "134cfb91942691909b4f52247ed891250461f7d5"
  "arm/p521/p521_jadd.S": "b8db4ad9c6779c7df60ddf4adeb612af34ec6228"
  "arm/p521/p521_jadd_alt.S": "72ab200549e3c328d758a5ac54760aac99051ecc"
  "arm/p521/p521_jdouble.S": "224d19622dc3ac34f91529a5c5a5bb5b45bfac51"
  "arm/p521/p521_jdouble_alt.S": "cc665375b93dfa43b77d0b98a52fb31fe1a77655"
  "arm/p521/p521_jmixadd.S": "69d9a23651e2a61e058749452b16294049af6fa2"
  "arm/p521/p521_jmixadd_alt.S": "3f88c6a93ccf9925fbafa917fc45de88c00f6ff5"
  "arm/p521/p521_jscalarmul.S": "d1e23517432b054e82d816c713e4e32033cc2056"
  "arm/p521/p521_jscalarmul_alt.S": "cea6854ab1c3dab450e1647a306fb59e192ae433"
  "arm/p521/unopt/bignum_montmul_p521_base.S": "1e8c0514a09a91d1cf5f5973533e727e137caf7e"
  "arm/p521/unopt/bignum_montsqr_p521_base.S": "db36339d7f2ef346638b8c08f413cf77c25a8553"
  "arm/p521/unopt/bignum_mul_p521_base.S": "7ebe8a1244b2adcc801df7180ef4a82cc0991463"
  "arm/p521/unopt/bignum_sqr_p521_base.S": "07d17ef9a3b6a6f3a2096fa8d573dba3b7aeddfd"
  "x86/p521/Makefile": "551e63ea11d4736e1ff1acf4fa7eec69533b9398"
  "x86/p521/bignum_add_p521.S": "e77710601903fb443dabeeee0951e65297298b1e"
  "x86/p521/bignum_cmul_p521.S": "2353b04bac3669b7d75307680659b66b11a464c5"
  "x86/p521/bignum_cmul_p521_alt.S": "263d4079d00bf232cd2ffeb30a886bf0a54763da"
  "x86/p521/bignum_deamont_p521.S": "982138f4e9e2ae524af8f808a1496a60fd6be3a3"
  "x86/p521/bignum_demont_p521.S": "dda3a860339e55db41bddba17314fe609792c642"
  "x86/p521/bignum_double_p521.S": "a03facc4eb923e3759d5600aa282c64bdbc87988"
  "x86/p521/bignum_fromlebytes_p521.S": "b633193f10d3f59aa096c67af0d78778d6319ee7"
  "x86/p521/bignum_half_p521.S": "7974caa9612c72bcdb2e82aa2c54e09e26e93d3e"
  "x86/p521/bignum_inv_p521.S": "391117086984779d032c5283b5483f63477d23e0"
  "x86/p521/bignum_mod_n521_9.S": "f637df91e32475af1a8204a133b2d727cd9cc408"
  "x86/p521/bignum_mod_n521_9_alt.S": "611420e925c737a4d44cee57ef3624d24c88e7cf"
  "x86/p521/bignum_mod_p521_9.S": "3eef5bce3a01b9f6cd989dfb39481463dbb05c9e"
  "x86/p521/bignum_montmul_p521.S": "48f848ed8b57619d30fed841d2f28dc0898db2fb"
  "x86/p521/bignum_montmul_p521_alt.S": "d04472339792c33110301f739e1d6e7ff4c3ae5a"
  "x86/p521/bignum_montsqr_p521.S": "c53abd60cdb2fe627e6f88e1094f55824f7e2505"
  "x86/p521/bignum_montsqr_p521_alt.S": "f7944a6ba508903cab03c94dff6fec04ec6e6c16"
  "x86/p521/bignum_mul_p521.S": "1f683e847bbaf4cfd8bdedaeed3b52a6a3b3492f"
  "x86/p521/bignum_mul_p521_alt.S": "628e1ccb76af76e9dee732b17f251d42ac07c19a"
  "x86/p521/bignum_neg_p521.S": "235f5edb102bf0116a521432ff82ca6e33aeccb7"
  "x86/p521/bignum_optneg_p521.S": "ce5c9cc39712c91561a492d9d2e72701e41e7c2e"
  "x86/p521/bignum_sqr_p521.S": "d50c09187886229fdb384cc2a2a5038cfdf6b91c"
  "x86/p521/bignum_sqr_p521_alt.S": "96b51558e7c00f4eadf0dc1afaaf85f75094858f"
  "x86/p521/bignum_sub_p521.S": "9cdcccb6e3595edcc23ab962f68cc9c38f27b951"
  "x86/p521/bignum_tolebytes_p521.S": "c849446d3b89e49f6f07ce07cbcfb1d1c39f3395"
  "x86/p521/bignum_tomont_p521.S": "2de21e94603458336d416a47013ad98a1eb7fe75"
  "x86/p521/bignum_triple_p521.S": "9876eff4a46bf29f4a571bcbc300f40fd2abf502"
  "x86/p521/bignum_triple_p521_alt.S": "3e86c96b61068a3ea1f7ecadb4139ba54f40880f"
  "x86/p521/p521_jadd.S": "7492e32f1c95316f9ac194c5e7a5ead5448df620"
  "x86/p521/p521_jadd_alt.S": "9e6077683cbb2457c98f2ff3fe74bf542130e49d"
  "x86/p521/p521_jdouble.S": "29daadfbcca3c78cb7c2bd80884ed74800f126aa"
  "x86/p521/p521_jdouble_alt.S": "89aacdccecde3b8a74488d05d0d5ccad06b2ed56"
  "x86/p521/p521_jmixadd.S": "b5a933f1d596bf52f5cfd9d61bd780e57f30f36a"
  "x86/p521/p521_jmixadd_alt.S": "b95b4baba083d896cc341a3e3c64238cf61ec09c"
  "x86/p521/p521_jscalarmul.S": "350b4f6248d125561d28d2e472884608e13ed73f"
  "x86/p521/p521_jscalarmul_alt.S": "aa235ebfd0c13ff0b0b7f5ca756eb882527aaaee"
  "x86/proofs/bignum_add_p521.ml": "fa34f1b22427f289186fdc8cd4e302cc5b93d5fc"
  "x86/proofs/bignum_inv_p521.ml": "7818632d286985c43e2166012e78b2c6e95cdc0d"
  "x86/proofs/bignum_mod_p521_9.ml": "aded88dccbe8326c6f1639539160ed059e2d6904"
  "x86/proofs/bignum_mul_p521.ml": "1e1056a126c80b5191f97da5d3b42a615e2725a9"
  "x86/proofs/bignum_sqr_p521.ml": "19e57ef82075d48f1434e9705743048c68b80735"
  "x86/proofs/bignum_sub_p521.ml": "4e4e92163138deda588373043808ecb3e1137355"
license: "Apache-2.0 OR ISC OR MIT-0"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-16"
changed_since_previous: "Initial external pin for campaign ecc-primitives (P-521 & Decaf448 cryptographic primitive review lane)."
---

# PIN-EXT-ext-s2n-bignum-p521: ECC Primitives (P-521): awslabs/s2n-bignum HOL Light verified P-521 assembly

AWS `s2n-bignum` HOL Light formally verified x86_64 (`x86/p521/*`) and ARM64 (`arm/p521/*`) assembly routines and proof scripts (`x86/proofs/*p521*.ml`) for NIST P-521 field arithmetic, modular reduction mod $p = 2^{521}-1$ and $n$, and Jacobian curve operations. Pinned read-only for campaign `ecc-primitives` to evaluate formal verification coverage and performance ceilings for P-521 verification in Bitcoin Core.

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `awslabs/s2n-bignum` (branch `main`)
- Commit: `662afc22c16f59e8c75d58b126958dc07be496a3` (SHA-1)
- Role: Formally verified (HOL Light) x86_64/ARM64 assembly reference for NIST P-521
- Lane: `as-deployed`
- License: `Apache-2.0 OR ISC OR MIT-0`
- Verified file blobs: 80
- Constant-time claim: yes (timing side-channel claims are in scope where supported by concrete evidence, 01 §3.5)

## Permalinks

- Repository at pinned commit: https://github.com/awslabs/s2n-bignum/tree/662afc22c16f59e8c75d58b126958dc07be496a3
- `LICENSE`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/LICENSE
- `arm/p521/Makefile`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/Makefile
- `arm/p521/bignum_add_p521.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_add_p521.S
- `arm/p521/bignum_cmul_p521.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_cmul_p521.S
- `arm/p521/bignum_deamont_p521.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_deamont_p521.S
- `arm/p521/bignum_demont_p521.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_demont_p521.S
- `arm/p521/bignum_double_p521.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_double_p521.S
- `arm/p521/bignum_fromlebytes_p521.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_fromlebytes_p521.S
- `arm/p521/bignum_half_p521.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_half_p521.S
- `arm/p521/bignum_inv_p521.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_inv_p521.S
- `arm/p521/bignum_mod_n521_9.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_mod_n521_9.S
- `arm/p521/bignum_mod_p521_9.S`: https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/bignum_mod_p521_9.S
