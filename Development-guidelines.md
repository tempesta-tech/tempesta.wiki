# Coding style

Tempesta uses C, C++ and Python programming languages and all the code must obey
the same coding style. We use the same
[coding style](https://github.com/tempesta-tech/tempesta/blob/master/CodingStyle),
slightly modified Linux kernel's one to be applicable to C++, for both the C and
C++ code. Python code must obey standard coding style described in
[PEP-8 document](https://www.python.org/dev/peps/pep-0008/).

Don't forget to check your code against
[common code smells](https://en.wikipedia.org/wiki/Code_smell#Common_code_smells)
before a commit.


# Versioning

Tempesta uses [Semantic versioning](http://semver.org/).


# Development branches

We use standard
[Git branching workflow](https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows).

**TODO** currently we have no **deveop** and release branches since there are
no releases and no CI system. **develop** branch must be created when
[Continuous Integration (#484)](https://github.com/tempesta-tech/tempesta/issues/484)
issue is finished and first release branch should be **0.5**. The branch must be
made [protected](https://help.github.com/articles/about-protected-branches/) to
require passed code review before merge.

Every feature or bug fix must be developed in designated developer's branch. We
name developer branches like `ak-47` or `ak-tdb` where `ak` are initials of a
developer and `47` or `tdb` is the issue number or name if it's not in github
issues yet. When the work is done a pull request from the branch is created and
published for a review. At least 2 other developers must agree with the change.
When the pull request is approved, the developer merges it into the **develop**
branch.

The **develop** branch must be continuously tested on the hardware testbed and
in Amazon cloud for performance and stability tests. It's supposed as
[alpha version](https://en.wikipedia.org/wiki/Software_release_life_cycle#Alpha).
When all the tests are passed and the code state is considered stable, changes
from the **develop** branch are merged int the **master** branch, which is
supposed as current
[release candidate](https://en.wikipedia.org/wiki/Software_release_life_cycle#Release_candidate)
available for external testing. Consequently, all bugs found in **master**
branch gets the **crucial** label and must be fixed ASAP.

**TODO** When
[Continuous Integration (#484)](https://github.com/tempesta-tech/tempesta/issues/484)
is done, the **master** branch protection must be strengthen by requirement of
passed [status checks](https://developer.github.com/v3/repos/statuses/).
The minimal status checks are passes CI tests. It's also worth adding automatic
[Coverity scan](https://scan.coverity.com/projects/tempesta-tech-tempesta) to
the statuses.

Bug fixes from the **develop** branch can be merged to
[release branches](https://github.com/tempesta-tech/tempesta/wiki/Development-Guidelines#releases)
as well. Basically, bug fixes must be applied to all supported releases (not
reached end of life (EoL) state).


# Testing

## Developer testing

Unit and functional tests must be successfully executed by a developer before
publishing a pull request for a review:

        $ cd tempesta && make test
        $ cd tempesta_fw/t/functional && ./run_tests.py

You can read more about functional tests in the
[README](https://github.com/tempesta-tech/tempesta/tree/master/tempesta_fw/t/functional#functional-tests-for-tempestafw).

A developer must create a new test or an appropriate issue for the test for
each bug fix, which wasn't found by the testing system, or a new feature.

## Continuous integration (CI)

Continuous integration is closely linked with
[continuous testing](https://en.wikipedia.org/wiki/Continuous_testing), the
subject of the section.

**TODO** this is subject for
[Continuous Integration (#484)](https://github.com/tempesta-tech/tempesta/issues/484)
issue.

To avoid bottlenecks in the continuous delivery (DI) pipeline all the tests
must be automated. The main difference between functional tests and CI tests is
that origins can require complex environment setups (e.g. managing cluster
nodes), longer time to run (e.g. tests for memory leaks) and powerful hardware
(e.g. for performance testing).


# Releases

Each
[release (or GA)](https://en.wikipedia.org/wiki/Software_release_life_cycle#General_availability_.28GA.29)
must be tagged in master, e.g.

        $ git tag
        0.5.0-pre7

Each release, e.g. 0.5.0, must have its own branch named by first two digits,
e.g. **0.5**. Bugfixes (i.e. versions 0.5.1, 0.5.2 etc.) must be fixated in the
branches as tags.

Each release (e.g. 0.5 aka 0.5.0) and a patch of a release (e.g. 0.5.1) must be
issued as a set of operating system packages.


# Continuous delivery (CD)

The **master** branch is assumed to provide new functionality to users on a
continuous basis, while release branches provide _stable_ versions ready for
usage in production.

**TBD** it has sense to automate building of operating system packages
([release automation](https://en.wikipedia.org/wiki/Application_release_automation))
for real continuous delivery and easier implementation of continuous deployment
of a user side. Currently we have scripts for packages building, but the process
is still manual. This is the subject for
[Continuous delivery (#786)](https://github.com/tempesta-tech/tempesta/issues/786)
issue.


# References

1. [Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html) by Martin Fowler.
1. [Continuous integration essentials](https://codeship.com/continuous-integration-essentials) by Codeship.
