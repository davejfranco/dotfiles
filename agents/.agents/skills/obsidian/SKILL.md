---
name: obsidian
description: >
  Read and write Dave's Obsidian vault at /home/daveops/Code/Personal/obsidian
  from any project. Capture personal reminders, work notes, knowledge, and
  DaveOps YouTube scripts; retrieve and summarize existing notes (for example
  videos made in a given month). Use when the user mentions the vault, Obsidian,
  second brain, save a note, remind me, inbox this, or asks what is already in
  the vault. Use when the user runs /obsidian or /skill:obsidian.
metadata:
  short-description: Capture and retrieve notes in Dave's Obsidian vault
---

# Obsidian vault

Operate on the vault from any repo. Do not open the Obsidian app.

## Vault root

`VAULT_ROOT=/home/daveops/Code/Personal/obsidian`

Every read, write, list, and grep uses an **absolute path** under this root.

## Before any action

1. Read `$VAULT_ROOT/AGENTS.md`. That file owns folder routing and style.
2. Read the relevant area `Index.md` (and nested indexes if the query is specific).
3. Classify the request as **capture**, **retrieve**, or both.
4. Load `references/operations.md` for path recipes, month names, and write rules.

## Hard rules

- Write only markdown notes under `VAULT_ROOT`.
- Never write outside the vault. Never touch `.obsidian/`.
- Never rename notes or folders. Never restructure the vault.
- Do not git commit or push unless the user asks.
- If the destination is unclear, write to `00-Inbox/`.
- After a write, report the vault-relative path and a one-line summary. Offer to move the note if the folder guess might be wrong.
- After a retrieve, answer first, then list the note paths you used.

## Capture

Place the note using `AGENTS.md` plus the routing table in `references/operations.md`.

- New note unless the user is appending to today's daily note or a named existing note.
- Keep notes short: heading + bullets. Add `date` frontmatter when the area already uses it.
- New YouTube scripts: copy `$VAULT_ROOT/05-Content/DaveOps/youtube/Script Template.md` and keep its sections.
- Update an `Index.md` only when creating a new **area** (new job, project, or year/month folder), not for every note.

## Retrieve

Search in this order:

1. Relevant `Index.md`
2. The matching folder
3. Keyword and synonym grep scoped to that folder
4. Summarize with file paths

Do not dump full notes unless the user asks for the full text.

## Examples

- "remind me to review the GHA runners script tomorrow" → daily note or `06-Personal/`
- "save this as an Onomondo production note" → `02-Jobs/Onomondo/`
- "what videos did I make in August?" → titles under `05-Content/DaveOps/youtube/scripts/<year>/agosto/`
