# Publishing checklist for the maintainer

This folder is ready to review locally. Nothing in it creates a repository,
drafts a release on GitHub, or publishes anything.

1. Review this source tree and the notices. Use the contents of the extracted
   `dungeon-crawler-carl-omarchy` directory as the repo root, so `README.md`
   and `install.sh` are at the top level. Do not commit the release ZIP itself,
   the checksum sidecar, your personal backup, VM images, or optional art.
2. Put that source in the intended GitHub repo,
   `dungeon-crawler-carl-omarchy`. Verify which branch and commit contain the
   exact code in this package before tagging. If the repo already has work,
   review the diff; do not force-push or overwrite its history.
3. In **Releases**, choose **Draft a new release**. Use tag `v0.1.0-rc.1`
   against that source commit, and title it **DCC Omarchy v0.1.0-rc.1**.
   Paste the contents of `RELEASE_NOTES.md` into the description and mark it
   as a prerelease, not a stable or latest release.
4. Optionally attach the supplied release ZIP and matching .sha256 file
   together so people can use the checked bundle instead of the tag's
   generated source archive. Save as a draft first and review its contents
   before publishing it yourself.
5. After publication, test the README's tagged clone with the actual repo
   account and run `bash install.sh --dry-run` inside the clone. The prerelease
   itself should not claim that this published link has already been tested.

See [GitHub's release instructions](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository).
