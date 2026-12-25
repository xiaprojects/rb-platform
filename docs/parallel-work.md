# Several developers and agents at the same time

Rules that keep people and agents, working at the same time in the same repositories, out of each
other's way. They come from trials: each one names what went wrong or nearly did.

## Before you start

1. **Rules and requirements count once they are on the main branch.** A draft in somebody's checkout
   is invisible to an agent that starts from the published branch, as [AGENTS.md](../AGENTS.md#git)
   asks. Publish first, then ask others to follow. If your work needs an unpublished draft, say so in
   the pull request. *(RBP-001 and RBP-004 both started while the development process existed only as
   uncommitted files.)*
2. **Take the number before you write.** The next free `RBP-nnn` is taken by its row in the
   [roadmap](../ROADMAP.md), merged by itself. Look at the open pull requests too. Numbers are never
   reused or renumbered: add new requirements with free numbers in between.
3. **Work in the folder of the issue**, as the next section says, and never in the main checkout.
4. **Say on the issue which files you will change**, and look at what the open pull requests change
   (`gh pr diff <n> --name-only`). Two issues that change the same function go one after the other. Two
   that only meet in the same file can go on; name the other one in the pull request.
5. **Reserve requirement numbers in the issue.** Two branches that both take "the next free number"
   merge without a conflict and leave two requirements with one name.

## One folder for each issue

```text
~/rb-avionics/                 the workspace
  roastbeef/  rbvoice/  ...    main checkouts: to read and to fetch
  rb-work/
    roastbeef-259/             issue 259 of roastbeef
      roastbeef/                 branch feature/roastbeef-259
    rb-platform-3/             issue 3 of rb-platform, which changes two repositories
      roastbeef/                 branch feature/rb-platform-3
      rbvoice/                   branch feature/rb-platform-3
      rb-vor/                    published version, no branch: only to read or to test against
```

```bash
tools/start_work.sh <issue address>                                     # one repository
tools/start_work.sh --repo rbvoice <issue address>                      # again, for each further one
tools/start_work.sh --repo rbvoice --with rb-vor <issue address>        # and a neighbour to test against
```

By hand, from the main checkout:
`git fetch && git worktree add --no-track -b feature/<repository>-<n> ../rb-work/<repository>-<n>/<repository> origin/<main>`

- **The folder and the branch have the repository and the number of the issue**, not of the repository that
  changes. The same key in every repository shows what belongs together. The number alone does not:
  most repositories have an issue 3.
- **A repository keeps its usual name in the folder.** Builds and tests look for `../roastbeef`. Here they
  find the version of this issue. With all worktrees side by side they find the main checkout, with
  somebody's unfinished files, and the test result means nothing. A neighbour that is missing gives
  an error: add it with `--with`.
- **One issue, one folder, one agent session at a time.** Two sessions can share a folder only if each
  has its own repository in it.
- **One pull request for each repository.** Each must be safe to merge alone and in any order. If one
  cannot, say so at its top, with the address of the other.
- This layout holds in every repository, also where an older guide names another folder or branch.

**What a worktree does not have.** Submodules, and the files that `.gitignore` matches: build results,
settings, `go.work`, virtual environments. Prepare it as the repository's guide says. A build without
`go.work` uses the published `goflying`, as GitHub does.

**What all worktrees still share.** Separate folders do not separate these:

- the stash, the branches and the tags of the repository. A branch can be open in one worktree only;
- network ports, `/tmp`, and the processor. Heavy suites, such as those with a browser, run one at a
  time on a computer. Stop only the programs you started;
- the bench unit, the dongles and the boards. One issue at a time: write on the issue when you take the
  unit and when you give it back, with the build that is left on it.

**When another pull request is merged first**, bring it in with `git fetch && git merge origin/<main>`, and
run the checks again. Do not rebase a branch that is already in review: the reviewer loses what was
read. If your work needs one that is not merged yet, start from that branch, make the pull request
against it, and say so. That one is merged first.

**After the merge**, or when the work is given up, from the main checkout:

```bash
git worktree remove ../rb-work/<key>/<repository>      # refuses if something is not committed: look at it
git branch -d feature/<key>                            # refuses if it is not merged
```

Do not add `--force` or `-D` before you know what would be lost.

## Split the work so that it can be done apart

6. **One requirement, one repository.** If two must change, write two requirements. A test in one
   repository must not make the other's half look done. *(RBP-001-30 needed rbvoice to publish a
   state and RB-01 to read it: it is now -35 and -30.)*
7. **The contract comes first, on its own.** Add the row to [contracts.md](contracts.md) with every
   line below, and merge it. Then each side is built and tested alone, in any order, against a fake.
   - the one program that writes it;
   - its values and unit;
   - what a missing value means, so that an old version on either side is understood;
   - what the reader sees when the writer stops;
   - who writes it again after RB-01 restarts: the bridge keeps its values in memory only.
8. **A copied file has a check that fails when the original changes**, in the CI of the repository
   that holds the copy. A check that runs only when the other repository lies beside it is skipped
   there. *(The alert list copied into rbvoice's tests was 17 types behind, and CI was green.)*
9. **One module for each function.** Two people can then work on two functions without meeting in the
   same file. Moving code and changing it go into separate commits where the tests allow it.

## A switch for a function

Every product gets these, so they work the same way everywhere:

- The switch is in a file or setting that an update **never overwrites**, not in a script that is
  installed again.
- **Missing means as before**, so an aircraft does not change behaviour with an update. If a new
  installation shall start differently, only its installer writes that.
- A value that cannot be read is reported and takes the default, but never starts something that
  records, transmits or controls.
- Off means off: not started, not loaded, its hardware free.
- The program publishes **what works**, not what is configured. On, but failed at the start, is
  published as not working.
- **Find who relies on the function**, and what they do when it is off. *(The RB-01 display muted its
  alert sound because the voice speaks the alert. With the voice switched off, neither was heard.)*
- Test every combination of switches, and a fault in each function while the others run.

## When you stop

Finished or not, leave this on the issue or in the pull request: the branch, what is built and what
is not, the decisions that wait for the function owner, and what another repository has to do next,
with its requirement number. The next agent starts with nothing else.
