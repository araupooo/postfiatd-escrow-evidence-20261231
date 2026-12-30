# Hosted CI status

- generate-evidence (manual): harness, clean-copy cmp, pin check,
  manifest, tamper-abort step, commits logs + MANIFEST.sha256.
- verify-evidence (push/dispatch): rerun byte-compare,
  sha256sum -c MANIFEST.sha256, tamper-abort step, pin check.
- tamper-abort-expected-failure (manual, .github/workflows/tamper.yml):
  appends to harness.py then runs sha256sum -c MANIFEST.sha256;
  EXPECTED TO FAIL (red) — failure evidences tamper detection.

No hosted run claimed beyond Actions tab.
