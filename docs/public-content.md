# What may be published

This repository is public, and so is its history: deleting a file later does not remove it.

## Never here

- Keys, tokens, passwords, licence files, device IDs, private addresses.
- Names, contacts, aircraft registrations, photos that identify someone, flight logs, cockpit audio.
- Security problems that are not fixed yet. Report them privately to the maintainer.
- Source code, designs or prices of commercial products, partner names, market research.
- Text, tables or figures copied from RTCA, EUROCAE, ICAO, SAE or manufacturer documents, and the
  documents themselves. Cite the document, the revision and the section, and write the design
  consequence in your own words.
- Contents or names of private repositories.

Material like this belongs in a private companion repository, proposed as
`rb-platform-commercial`. Refer to it from here, if you must, as "handled privately".

## Before you push

```bash
tools/check_public.sh
```

No file that `.gitignore` matches may be in the push, tracked or not ([AGENTS.md](../AGENTS.md#git)).

It looks for the usual mistakes in the files git would publish. It cannot recognise a private
idea or a copied paragraph, so read your diff as well.
