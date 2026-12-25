# Function owners

A function owner decides what a function does and approves pull requests for it. An AI agent is
never an owner and never approves or merges. A pull request with a safety impact is approved by hand:
[who approves what](development-process.md#who-approves-what).

| Function | Owner |
|---|---|
| All functions | `xiaprojects` |

To take over a function, ask in an issue. The maintainer adds you to this table **and** to
`.github/CODEOWNERS` of the product repository. The table alone does not enforce anything.

## What makes it enforced

On GitHub, in each product repository:

1. a `CODEOWNERS` file with the owner of each path;
2. a rule on the main branch that requires a pull request, an approval from a code owner and
   green checks, with no direct pushes.

GitHub does not let an account approve its own pull request. An agent that works with the owner's
login opens the pull request as the owner, so the owner cannot approve it and rule 2 blocks the
merge. Give agents their own account, with write access and no admin rights, before turning the
rule on.

Two owners are needed for changes to sensor decoding, alerts, attitude or air data, and for any
interface in [contracts.md](contracts.md), as soon as there is a second person to ask.
