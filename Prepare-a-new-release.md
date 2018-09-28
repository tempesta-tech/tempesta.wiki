Continuous Delivery can complete the current manual from beginning to end, but it's not configured/implemented yet and manual actions are required [#786](https://github.com/tempesta-tech/tempesta/issues/786) . The document shouldn't be abandoned on CD arrival, it should document CD behaviour instead. 

## Uploading releases to GitHub

Currently we use the simplest way to distribute releases: uploading them to GitHub. It feels OK for Alpha version releases, but it's very inconvenient to distribute updates to existing TempestaFW users. It's also not very easy to support multiple distributives. Future releases must be shipped via software repositories, see [#762](https://github.com/tempesta-tech/tempesta/issues/762).

## Release check list

After a new release is build and uploaded the following list of actions **must** be performed to assure the the uploaded release is fully functional.

* [X] Only release branch are packaged, not bugfix or feature branch. Currently only one release branch exists: `release-0.5`
* [X] [Release](https://github.com/tempesta-tech/tempesta/blob/871200e5c64c1016dfe4891f365bc78d910cb97c/tempesta_fw/tempesta_fw.h#L34) version must be bumped.
* [X] [Changelog](https://github.com/tempesta-tech/tempesta/blob/master/pkg/debian/changelog#L1) must be updated.
* [X] Actual commit in the release branch used to build the package must be marked by a git tag with name equal to release version.
* [X] Clean environment must be used to build the package.
* [X] Build the package
* [X] Assure that the package is fully functional: package has the correct version number, it can be successfully installed, and once installed, it normally operates (better is to run functional tests against the built artefact). 
* [X] Upload the package
* [X] Assure that the [installer script](https://github.com/tempesta-tech/tempesta/wiki/Install-from-packages) installs the last uploaded version.

## Instructions

### Prerequisites

Install clean Debian 9 and update to the last version.

Configure packager information:
```sh
export DEBEMAIL="info@tempesta-tech.com"
export DEBFULLNAME="Tempesta Technologies, Inc."
```

**[TODO]:** Configure digital signatures to sign packages after build. At the moment packages are unsigned.

Install all packages required for packaging: 
```sh
sudo apt-get install devscripts build-essential lintian
```

### Packaging Linux kernel

[Consult the manual in the separate repo.](https://github.com/tempesta-tech/linux-packages/blob/master/README.md)

### Packaging Tempesta

It's much simpler:
```sh
git clone https://github.com/tempesta-tech/tempesta.git -b release-0.5
cd tempesta
ln -s pkg/debian/ debian
debuild -us -uc
cd ..
```
The binary package will be saved as `tempesta-fw-dkms_<VERSION>_amd64.deb`. Other files are required to distribute the TemestaFW through software repository.

### Testing the built artefacts

Install clean Debian 9 system and follow the [installation guide](https://github.com/tempesta-tech/tempesta/wiki/Install-from-packages). Assure that the correct version is installed and it's operational.

### Uploading to GitHub

Imagine, that version `0.5.4` is build for `release-0.5` branch.

Mark the commit used for the build and build the package.
```sh
git tag 0.5.4
git push --tags 
```

Once package is built and tested, create [a new release on GitHub](https://help.github.com/articles/creating-releases/), tag, used to publish the release must follow the scheme: `<distro-version>/<release_version>`:
```sh
debian-9/0.5.4
```

Tick `Pre-Release` gauge for alpha releases.
