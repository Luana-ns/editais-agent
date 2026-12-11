# ADR 0003: Public procurement notices as the domain

**Status:** accepted

**Context:** The project needs real, messy documents that anyone can download, and a task that's common in industry. Private data can't be used.

**Decision:** Brazilian public procurement notices from official open-data portals. They have the hard parts of document extraction (scans, many pages, values in words, missing fields) and the fields can be validated by rules.

**Consequences:** Each source's terms of use are checked and recorded before documents are added. Documents with personal data are excluded.
