# rlt-ti
Independent verification of Carina Nicolosi's True Intelligence architecture.

Milestone RLT-TI-001a — local bootstrap, pending independent review.

- [Research specification](docs/RLT-TI-001.md)
- [Source manifest](sources/manifest.json)
- [Obligation register](claims/obligations.json)
- [Initial verification record](evidence/check-output.txt)

Requires Python 3.8+ (standard library only). From repository root:

```sh
python3 check.py
python3 -m unittest discover -s tests -v
# After obtaining the original PDF from SSRN:
python3 check.py --source sources/ssrn-6636339.pdf
```

The PDF is intentionally excluded from tracking. No Lean or RLT kernel execution is claimed. [RLT](https://github.com/thinkthoughts/rlt) remains unchanged. Computational checks are finite reproductions, not general proofs. No physical or clinical validation is claimed.
