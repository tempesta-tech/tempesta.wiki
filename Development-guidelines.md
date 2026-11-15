## Coding style

Tempesta uses C, C++ and Python programming languages and all the code must obey
the same coding style. We use the same
[coding style](https://github.com/tempesta-tech/tempesta/blob/master/CodingStyle),
slightly modified Linux kernel's one to be applicable to C++, for both the C and
C++ code. Python code must obey standard coding style described in
[PEP-8 document](https://www.python.org/dev/peps/pep-0008/).

Don't forget to check your code against
[common code smells](https://en.wikipedia.org/wiki/Code_smell#Common_code_smells)
before a commit.

Enable Git hooks:
```
git config --local core.hooksPath .githooks/
```

### Mandatory validation

The coding style is automatically checked by `scripts/checkpatch.pl`, a slightly
modified appropriate script from the Linux kernel, by a git hook on commit.
Git commit fails even on warnings, but not all warnings are harmful, so the
committing procedure is:
1. `git commit -a`
2. check all the warnings and errors printed by the script and fix them if necessary
3. if some warnings or errors don't make sense use `git commit -n -a` to finally
   commit the changes


## AI Assistance

We use ChatGPT and Codexa with some Claude for code review and boilerplate code
generation. The AI tool guides are defined in AGENTS.md, which is just imported by
CLAUDE.md.

AI tools *can* increase performance of development and QA teams, but also can
significantly degrade code quality and team efficiency.

At least these rules must be followed to preserve the code quality and the team
performance:

1. Always fully read and understand the AI generated code. If necessary, ask a chat
   or an agent about proposed changes. Always. Line by line. If you generate
   thousands of lines of documentation, issue or code and just submit it for a
   review, then reviewers are just buried under huge changes, most of which makes
   little sense. *You are responsible for every line you submit.*
2. Ask AI about the code. If you're a Python/QA, then now you can get the knowledge
   about the C/C++ code, which you're testing with the help of an AI. If you're not
   familiar with Python, the Linux kernel and/or other technology, you can get your
   questions answered (correctly in most cases). Use the opportunity.
3. Be transparent about the role of AI in your work. Don't just publish a pull
   request or an issue with no information whether it was done by an AI. By default
   we expect that AI is used only as an assistant, not the main author. For example,
   this chapter was fully written by a human and AI was used only as a reviewer, with
   no any text changes.
4. Use AI to review your pull requests before publishing them for review and say
   explicitly in each PR that it was reviewed with AI, e.g. "reviewed with
   GPT-5.6-sol High".

### Workflow

For sophisticated features development following workflow should be used to get
maximum code quality:

1. Start with no-code *planning* mode (`/plan` in Codex CLI). Do as many iterations
   as the design looks good. Require testing, performance and scalability features of
   the code. Plan CLI, configuration changes and the documentation changes.
2. Using the *plan* develop the code.
3. Ask an agent to review the code and do required changes
4. Review the code. Ask an agent to fix it or do manual fixes and comments.
5. Finally, review the code with another AI agent


## Development branches

We don't use standard
[Git branching workflow](https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows).
Instead, we aim rapid features development and high reliability with release
branches. There are 3 types of branches:
1. **master** - current development (HEAD) branch, relatively unstable. All new
   features (issues labeled as `enhancement`) are here. It can be considered as
   [alpha version](https://en.wikipedia.org/wiki/Software_release_life_cycle#Alpha).
1. **release** (e.g. **release-0.5.0**) - quite stable branches. Only bugfixes
   (issues labeled as `bug`) are here. All bugs found in the branches get the
   **crucial** label and must be fixed ASAP.
1. **development** (named with a developer initials, the issue number and short
   description, e.g. **ak-1377-h2-fixes**) - a personal developer
   branches, which at some point are merged into **master**.

**master** and **release** branches are protected, so a pull request must pass
code review and all CI tests before being merged into the branches.

Every feature or bug fix must be developed in designated developer's branch. We
name developer branches like `ak-47` or `ak-tdb` where `ak` are initials of a
developer and `47` or `tdb` is the issue number or name if it's not in github
issues yet. When the work is done a pull request from the branch is created and
published for a review. At least 2 other developers must agree with the change.
When the pull request is approved, the developer merges it into the **master**
branch.

Our team members create their development branches in the main,
[Tempesta FW repo](https://github.com/tempesta-tech/tempesta), **not forks**.
This makes code review of developer pull requests easier since a reviewer don't
need to clone a new fork of the repo. Everyone (everyone in our team does code
reviews) in our team don't need to keep repo clones of everyone.
Pull request (and branch) from a cloned repo is a good and only the option for
an external contributor, not a team member.

Bug fixes from the **master** branch can be merged to
[release branches](Development-Guidelines#releases)
as well. Basically, bug fixes must be applied to all supported releases (not
reached end of life (EoL) state).


## Commit messages and problem description

Please pay attention to commit messages. When you submit a commit, imagine a
developer (or yourself say in one year from now) resolving a problem with the
code and trying to understand the reason for the change.

### Format and Rules

A commit message consists of a subject line, followed by an empty line,
an optional body, and optional trailers.

* The subject must be capitalized, use the imperative mood, and be no
  longer than **72 characters**.
* Leave **one empty line** between the subject and the body.
* Wrap all body lines at **72 characters**.
* The body must explain **why** the change was made, not **how** it
  was implemented.
* An issue number is not a description and cannot replace a clear
  explanation of the fix. The commit message must describe the issue
  being fixed.
* If the commit is associated with an issue, you may reference its
  identifier using the `Issue:` trailer.
* If a commit is part of a multi-commit change, use the `Part-of:`
  trailer to group related commits under a shared feature or fix name.

**Good:**

```text
Parse HTTP/2 frame headers correctly

Malformed frame headers can cause the parser to misread payload
boundaries, accept invalid lengths, and desynchronize the connection
state. When that happens, later frames may be interpreted against the
wrong stream or skipped entirely, making recovery impossible. This
change rejects invalid headers before they can affect subsequent reads.

Issue: #1234
```

**Bad:**

```text
Parse HTTP/2 frame headers correctly

Fixes #1234 adding better parsing of frame headers
```

**Bad:**

```text
The function `tfw_xyz()` should not set flag `ABC`
```

The first bad example doesn't explain the changes, it only refers to the issue. The second bad example explains the implementation instead of the reason for the change.

### Series of Related Commits

When a feature is implemented as multiple commits that logically
represent a single change, add the `Part-of:` trailer to each commit.

Example with two commits that fix a single HTTP/2 issue in steps:

```text
Introduce stream-level flow control tracking for HTTP/2

HTTP/2 connections may stall when stream-level flow control state is
not tracked consistently across DATA frame processing. This change
adds the necessary bookkeeping to observe per-stream window usage,
but does not yet modify the behavior.

Part-of: http2-flow-control-stall-fix
```

```text
Fix HTTP/2 connection stall caused by missing flow control updates

Previously, streams were not correctly updating flow control state
during DATA frame processing, causing the connection to stop reading
further frames. This change uses the previously introduced tracking
to correctly advance the window and restore normal flow.

Part-of: http2-flow-control-stall-fix
```

## Versioning

Tempesta uses [Semantic versioning](https://semver.org/). If you prepare a pull
request with some fixes to release branch, e.g. `release-0.5.0`, please update
the minor version in `TFW_VERSION` in `tempesta/tempesta_fw/tempesta_fw.h`,
e.g. update it from `"0.5.0"` to `"0.5.1"`.

Your pull request may contain several patches (commits) and only one of them
changes the version, so please put a new version tag to the accumulated change.
Thus, in the branch `release-0.5.0` we'll have many tags for minor versions
(patch levels): `0.5.1`, `0.5.2` etc.


## Testing

### Developer testing

Unit and functional tests must be successfully executed by a developer before
publishing a pull request for a review:

        $ cd tempesta && make test
        $ cd tempesta-test && ./run_tests.py

You can read more about functional tests in the
[README](https://github.com/tempesta-tech/tempesta-test/blob/master/README.md).

A developer must create a new test or an appropriate issue for the test for
each bug fix, which wasn't found by the testing system, or a new feature.

### Continuous integration (CI)

Continuous integration is closely linked with
[continuous testing](https://en.wikipedia.org/wiki/Continuous_testing), the
subject of the section.

To avoid bottlenecks in the continuous delivery (CD) pipeline all the tests
must be automated. The main difference between functional tests and CI tests is
that origins can require complex environment setups (e.g. managing cluster
nodes), longer time to run (e.g. tests for memory leaks) and powerful hardware
(e.g. for performance testing).

We use two repositories for testing Tempesta FW - `tempesta-test` and `tempesta` so 
you should use the same branch names in these repositories if you 
create/modify/enable tests in `tempesta-test` for your `tempesta` branch.

#### Current CI jobs from Jenkins:

##### (PR)tempesta 
1. Tempesta branch - branch from PR merged with `master` (or `release-x.x.x` branch); 
2. Test branch - branch from PR (if this branch exists in Tempesta-test repo or `master`);
3. Stages: 
   - kernel_build (optional);
   - Tempesta build;
   - Unit tests;
   - TLS tests;
   - python local tests;
   - python local tests with TCP segmentation 1;
   - python remote tests;
4. [Link](http://tempesta-vm.cloud.cherryservers.net:8080/job/(PR)tempesta/).

It jobs works for release branch. This job just use `release-x.x.x` test branch if PR is created for release Tempesta branch.

##### (PR)Tempesta-test
1. Tempesta branch - branch from PR (if this branch exists in Tempesta repo or `master`);
2. Test branch - branch from PR merged with `master`;
3. Stages: 
   - kernel_build (optional);
   - Tempesta build;
   - python local tests;
   - python local tests with TCP segmentation 1;
   - python remote tests;
4. [Link](http://tempesta-vm.cloud.cherryservers.net:8080/job/(PR)tempesta-test/).

##### Daily tests
1. Tempesta branch - master;
2. Test branch - master;
3. Stages: as in (PR)Tempesta;
4. [Link](http://tempesta-vm.cloud.cherryservers.net:8080/job/Daily_remote_tests/).

##### Jobs with manual control

You can run tests on CI for various Tempesta and Tempesta-test branches. And also you can change tests params, MTU and remote/local setup.
[Link](http://tempesta-vm.cloud.cherryservers.net:8080/job/Run_remote_tests/build?delay=0sec)

See [tempesta-ci](https://github.com/tempesta-tech/tempesta-ci) repo for more info.


## Releases

Each
[release (or GA)](https://en.wikipedia.org/wiki/Software_release_life_cycle#General_availability_.28GA.29),
including minor versions (patch level) must be tagged, e.g.

        $ git tag
        0.5.0-pre7

Each release, e.g. 0.5.0, must have its own branch named by first two digits,
e.g. **0.5**. Bugfixes (i.e. versions 0.5.1, 0.5.2 etc.) must be fixated in the
branches as tags.

Each release (e.g. 0.5 aka 0.5.0) and a patch of a release (e.g. 0.5.1) must be
issued as a set of operating system packages.

### Release procedure

Releases are issues in following steps:
1. all the issues from current
   [milestone](https://github.com/tempesta-tech/tempesta/milestones) are closed.
1. the code is analyzed by
   [Coverity scan](https://scan.coverity.com/projects/tempesta-tech-tempesta)
   and all the relevant reported code issues are fixed in context of a new,
   and the latest, issue in the milestone (please open a new issue by report
   of static analysis).
1. long running tests are successfully passed on the same platform with CI.
1. new packages are built for the current Linux kernel and Tempesta FW
   (Continuous delivery is described at the below).
1. new branch and tag are created for the release.


## Continuous delivery (CD)

The **master** branch is assumed to provide new functionality to users on a
continuous basis, while release branches provide _stable_ versions ready for
usage in production.

**TBD** it has sense to automate building of operating system packages
([release automation](https://en.wikipedia.org/wiki/Application_release_automation))
for real continuous delivery and easier implementation of continuous deployment
of a user side. Currently we have scripts for packages building, but the process
is still manual. The packages must be automatically tested in VMs.
This is the subject for
[Continuous delivery (#786)](https://github.com/tempesta-tech/tempesta/issues/786)
issue.

Users can setup their package managers, e.g. `apt` or `dnf`, to pull the
pre-built packages from our servers.


## Documentation

This Wiki is updated by the code developers. Please use this template when
you update the wiki:

***
##### cache - H5 tag for this directive

```
Syntax:         cache <mode>;
Default:        cache 2;
Context:        global
Reconfig:       false
Repeat:         false
```

There should be additional information about the directive here. Add configuration examples
for common presets or common use cases for every directive. Especially implicit directives.

***

This is real example for `cache` directive. Here:

- `Syntax` - description of the directive syntax;
- `Default` - value by default. This should be `disabled` if directive disabled by default;
- `Context` - specify the scope for every directive. E.g. `cache_bypass` may be 
listed out of any directive blocks, inside `vhost` block and inside `location` block;
- `Reconfig` - `true` | `false`. Specify whether this directive is [on-the-fly](On-the-fly-Reconfiguration.md) configuration;
- `Repeat` - `true` | `false`. Specify whether this directive can be used multiple times;

You can edit the wiki using the GitHub web interface or work with it as any
other repo clonning it from git@github.com:tempesta-tech/tempesta.wiki.git

### Syntax 

We maintain the Wiki in a GitHub [repository](https://github.com/tempesta-tech/tempesta/wiki),
so a GitHub Flavored Markdown [extension](https://github.github.com/gfm/) (a.k.a. GFM)is used.

**Please after commit check how the changes look on the [website wiki](https://tempesta-tech.com/knowledge-base/).**
The website wiki is generated by the Pythom library [Marko GFM](https://marko-py.readthedocs.io/en/latest/extensions.html)
and rendered with [Prism](https://prismjs.com/). E.g. note that it has more
restricted set of [supported languages](https://lucidar.me/en/web-dev/list-of-supported-languages-by-prism/)
for code snippets. Couple of rules to follow:

* the website wiki has it's own headers, so the top header in the wiki is `##`, not `#`
* to make a link to a wiki page from another one, use the page name, without any slashes
  or domain. E.g. `[PURGE](Caching-Responses)` is correctly displayed on the GitHub and
  website wikis, while
  `[PURGE](/Caching-Responses)` or `[PURGE](https://github.com/tempesta-tech/tempesta/wiki/Caching-Responses)`
  are broken.


## Technical debt documentation

If changes made to code left place for further improvements, 'to do' mark should be left in code in format:

```
/* TODO #3456: Short description of planned improvements */
```

For the improvement should be created issue and its number should be referred in the `TODO` comment along with
short description of it. Please do not use `FIXME` for that purpose, so it can be left for private use in drafts by developers.


## References

1. [Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html) by Martin Fowler.
1. [Continuous integration essentials](https://codeship.com/continuous-integration-essentials) by Codeship.
1. [A successful Git branching model](http://nvie.com/posts/a-successful-git-branching-model/).
