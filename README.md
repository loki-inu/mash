# [loki-inu/mash](https://mash.pkgx.sh/u/loki-inu/)

## `mash relnote`

relnote is a zero-dependency CLI that turns git commits into release notes and a changelog.

### Usage

```sh
$ mash relnote
# release notes from the latest tag to HEAD

$ mash relnote --since v1.2.0 --until v1.3.0

$ mash relnote --next-version

$ mash relnote --since v1.2.0 --changelog CHANGELOG.md --changelog-title v1.3.0

$ mash relnote --output notes.md --quiet
```
