# Coding style

Tempesta uses C, C++ and Python programming languages and all the code must obey the same coding style. We use the same [coding style](https://github.com/tempesta-tech/tempesta/blob/master/CodingStyle), slightly modified Linux kernel's one to be applicable to C++, for both the C and C++ code. Python code must obey standard coding style described in [PEP-8 document](https://www.python.org/dev/peps/pep-0008/).


# Versioning

Tempesta uses [Semantic versioning](http://semver.org/).


# Development branches

Every feature or bug fix must be developed in designated developer's branch. When the work is done a pull request from the branch is created and published for a review. At least 2 other developers must agree with the change. When the pull request is approved, the developer merges it into **master** branch.

**TBD** we need per-release branches with stable (tested) code and a development branch where all developer's branches are merged to. The development branch must be continuously tested on the hardware testbed and in Amazon cloud for performance and stability tests. The last is the subject for https://github.com/tempesta-tech/tempesta/issues/484. When all the tests are passed, changes from development branch are merged to **master**, which is supposed as current [alpha](https://en.wikipedia.org/wiki/Software_release_life_cycle#Alpha) available for external testing.


# Testing

Unit and functional tests must be successfully executed by a developer before publishing a pull request for a review:

        $ cd tempesta && make test
        $ cd tempesta_fw/t/functional && ./run_tests.py

You can read more about functional tests in the [README](https://github.com/tempesta-tech/tempesta/tree/master/tempesta_fw/t/functional#functional-tests-for-tempestafw).

**TBD** CI system.


# Releases

**TBD** The release policy must declare when the code becomes "stable" and how to apply bug fixing patches to current development branch and all the previous releases, when packages are built for master and release versions. Alpha to Beta and Beta to GA trasitions must be defined.