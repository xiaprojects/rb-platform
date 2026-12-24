# Function owners

A function owner decides what a function does and approves pull requests for it. An AI agent is
never an owner and never approves or merges.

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

Two owners are needed for changes to sensor decoding, alerts, attitude or air data, and for any
interface in [contracts.md](contracts.md), as soon as there is a second person to ask.
