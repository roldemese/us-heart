# 🇺🇸 The American heart

A public-source map of the U.S. federal government, the Constitution, and continuity of government.

This repository holds the U.S. continuity-of-government record: the full text of the Constitution, a map of the federal government and the armed forces, the presidential and agency lines of succession, the continuity policy stack, California's continuity rules, saved official source texts, and a dated timeline of federal events. The folder-by-folder index is in [CONTENTS.md](CONTENTS.md). For a citizen's walk through the same material, start at [america/README.md](america/README.md).

## Public sources only

Everything here comes from public, official sources, such as archives.gov, senate.gov, congress.gov, uscode.house.gov, the Federal Register, FEMA, and California official sites. Names and claims carry a source and a checked date. Anything that could not be confirmed is marked **UNVERIFIED**. Nothing here is legal advice.

Some notes were written while this record lived inside a larger workshop repository, under a folder named `us_heart/`. In this repository that folder is the root, so read a path like `us_heart/military/` as `military/`.

## The U.S. Code: manifest only

The U.S. Code is kept here as a manifest, not as the full text. The full official XML and XHTML (about 1.1 GB) are not in this repository. What is here, in [`us_code/`](us_code/README.md):

- [us_code/MANIFEST.md](us_code/MANIFEST.md): the release point (Public Law 119-149, November 23, 2026), the official download URLs, and the SHA-256 of every file.
- [us_code/SHA256SUMS](us_code/SHA256SUMS) and [us_code/SHA256SUMS.json](us_code/SHA256SUMS.json): the checksums.
- [us_code/fetch_and_verify.sh](us_code/fetch_and_verify.sh): downloads the official all-titles zips from the Office of the Law Revision Counsel, unpacks them, and checks every file against the checksums.

To fetch and verify the full Code, from the root of this repository run:

```
bash us_code/fetch_and_verify.sh
```

It needs `curl`, `unzip`, and `sha256sum`. It writes the unpacked files to `us_code/xml/` and `us_code/xhtml/`, which are gitignored. The script ends with `OK` only if every file matches the manifest.

## License

The original material in this repository is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE).

The underlying works of the U.S. federal government, including the Constitution, the U.S. Code, statutes, executive orders, Federal Register documents, and federal agency publications, are in the public domain in the United States (17 U.S.C. 105). California state legal texts are included as published by the State of California. The cover image is credited in [CONTENTS.md](CONTENTS.md).
