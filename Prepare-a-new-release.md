Continuous Delivery can complete the current manual from beginning to end, but it's not configured/implemented yet and manual actions are required [#786](https://github.com/tempesta-tech/tempesta/issues/786) . The document shouldn't be abandoned on CD arrival, it should document CD behaviour instead. 

## Release check list

After a new release is build and uploaded the following list of actions **must** be performed to assure the the uploaded release is fully functional.

* [X] Only release branch are packaged, not bugfix or feature branch. Currently only one release branch exists: `release-0.8`
* [X] [Release](https://github.com/tempesta-tech/tempesta/blob/d8e59204e4164e4cc91365cec01e79646b56bc36/fw/tempesta_fw.h#L36) version must be bumped.
* [X] [Troubleshooting](https://github.com/tempesta-tech/tempesta/blob/master/scripts/troubleshooting/system_verification.py#L24) allowed kernel version must be bumped. Also, please other requirements
* [X] [Changelog](https://github.com/tempesta-tech/tempesta/blob/master/pkg/debian/changelog#L1) must be updated.
* [X] Check for changes [Wiki Page 1](https://github.com/tempesta-tech/tempesta/wiki/Install-from-packages), [Wiki Page 2](https://github.com/tempesta-tech/tempesta/wiki/Install-from-Sources)
* [X] Actual commit in the release branch used to build the package must be marked by a git tag with name equal to release version.
* [X] Clean environment must be used to build the package.
* [X] Build the package
* [X] Assure that the package is fully functional: package has the correct version number, it can be successfully installed, and once installed, it normally operates (better is to run functional tests against the built artefact). 
* [X] Upload the package to Nexus ant GitHub releases page.

## Instructions

### Prerequisites

Install clean Ubuntu 24.04 LTS and update to the last version.

Clone the `tempesta` and `tempesta-ci` repositories:
   ```bash
   git clone https://github.com/tempesta-tech/tempesta.git -b <release-branch>
   git clone https://github.com/tempesta-tech/tempesta-ci.git
   ```

**[TODO]:** Configure digital signatures to sign packages after build. At the moment packages are unsigned.

### Packaging Linux kernel

Just run release script:

`tempesta-ci/scripts/kernel_release.py --tempesta_path /home/ubuntu/tempesta --release-version 0.8.0 --token <access_token>`
   * create [access_token](https://docs.github.com/ru/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-fine-grained-personal-access-token) with owner Tempesta-Tech and request the access (token might be accepted by organization owner)

This script will create a new release on https://github.com/tempesta-tech/linux-5.10.35-tfw/releases.

We have [Jenkins job](https://173.0.146.228:8080/view/CD/job/Deploy_release/) 
to create release page for kernel repositories.

[Consult the manual in the separate repo (deprecated).](https://github.com/tempesta-tech/linux-packages/blob/master/README.md)

### Packaging Tempesta

1. Install the required kernel version:
   ```bash
   sudo ./tempesta-ci/scripts/kernel_installer.py --make_default --install-only --tempesta_path=/home/ubuntu/tempesta
   ```
2. Disable graphical terminal and reboot the system for a new kernel version:
   ```bash
   echo 'GRUB_TERMINAL="serial console"' | sudo tee -a /etc/default/grub
   sudo update-grub
   sudo reboot
   ```
3. Check the kernel version - `uname -r`, it should have a similar pattern - `5.10.35.tfw-669c591`
4. Install build [dependencies](https://github.com/tempesta-tech/tempesta/wiki/Install-from-Sources#install-build-dependencies-1) for Tempesta FW.
5. Build Tempesta FW:
   ```bash
   cd tempesta
   make
   ```
6. Configure packager information:
   ```bash
   export DEBEMAIL="info@tempesta-tech.com"
   export DEBFULLNAME="Tempesta Technologies, Inc."
   ```
7. Change kernel version in `pkg/debian/control` for `linux-headers` and `linux-image` to current kernel version (from `uname -r`)
8. Install build requirements:
   ```bash
   sudo apt-get install devscripts build-essential lintian debhelper -y
   ```
9. Create symlink and run build:
   ```bash
   ln -s pkg/debian/ debian
   debuild -us -uc
   cd ..
   ```
The binary package will be saved as `tempesta-fw_<VERSION>_amd64.deb`. Other files are required to distribute the TemestaFW through software repository.

### Testing the built artefacts

Run installation of built package tempesta-fw_<VERSION>_amd64.deb on clean Ubuntu24

`sudo apt install ./tempesta-fw_0.8.0_amd64.deb`

Install clean Ubuntu 24.04 system and follow the [installation guide](Install-from-packages). Assure that the correct version is installed and it's operational.

### Uploading to Nexus

Navigate to [Nexus](http://5.199.170.3:8081/#browse/browse:tempesta) and upload builded tempesta-fw package via `Upload component` button.
> If you receive a network error and, after 5 retries, still can’t upload the build, check the upload request details in the browser’s network tab. Then, use those details to make a cURL request and upload directly from the virtual machine used to build it.

### Uploading to GitHub

Imagine, that version `0.5.4` is build for `release-0.7` branch.

Mark the commit used for the build and build the package.
```bash
git tag 0.7.0
git push --tags 
```

Once package is built and tested, create [a new release on GitHub](https://help.github.com/articles/creating-releases/), tag, used to publish the release must follow the scheme: `<distro-version>/<release_version>`:
```bash
ubuntu-22/0.7.0
```

Tick `Pre-Release` gauge for alpha releases.
