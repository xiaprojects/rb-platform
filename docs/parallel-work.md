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
3. **Name the worktree `<repository>-<requirement>` and put it beside the others**, like
   `../rbvoice-rbp001`. Everyone then sees who works on what with `git worktree list`, and tools and
   tests that look for `../roastbeef` still find it.

## Split the work so that it can be done apart

4. **One requirement, one repository.** If two must change, write two requirements. A test in one
   repository must not make the other's half look done. *(RBP-001-30 needed rbvoice to publish a
   state and RB-01 to read it: it is now -35 and -30.)*
5. **The contract comes first, on its own.** Add the row to [contracts.md](contracts.md) with every
   line below, and merge it. Then each side is built and tested alone, in any order, against a fake.
   - the one program that writes it;
   - its values and unit;
   - what a missing value means, so that an old version on either side is understood;
   - what the reader sees when the writer stops;
   - who writes it again after RB-01 restarts: the bridge keeps its values in memory only.
6. **A copied file has a check that fails when the original changes**, in the CI of the repository
   that holds the copy. A check that runs only when the other repository lies beside it is skipped
   there. *(The alert list copied into rbvoice's tests was 17 types behind, and CI was green.)*
7. **One module for each function.** Two people can then work on two functions without meeting in the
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
