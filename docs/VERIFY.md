# Verifying the Contributor Rules (`protocol/protocol.txt`)

If you want to verify that the contributor rules fetched from `https://shrincs.review/protocol.txt` match the signed
release in Git, run any of the three checks below from the repository root:

## 1. Check the SHA-256 digest

```sh
sha256sum protocol/protocol.txt
curl -s https://shrincs.review/protocol.txt | sha256sum
```

Compare against [`protocol/SHA256SUMS`](../protocol/SHA256SUMS).

## 2. Verify the minisign signature

```sh
minisign -Vm protocol/protocol.txt -P RWTmg4hI1YGU61INNVeTddrJw4xkY7NXezQqohluZhCKppkdgSXlOmbX
```

The active public key is stored in [`protocol/shrincs-protocol.pub`](../protocol/shrincs-protocol.pub), and full key
validity windows are recorded in [`protocol/signing-keys.json`](../protocol/signing-keys.json).

## 3. Verify the signed Git tag

```sh
git -c gpg.ssh.allowedSignersFile=protocol/allowed_signers tag -v protocol-v0.3.9
```

For full signing-key history, see [`protocol/README.md`](../protocol/README.md#signing).
