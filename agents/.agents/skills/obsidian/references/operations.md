# Vault operations

Read `$VAULT_ROOT/AGENTS.md` first. This file is recipes, not a second map of the vault.

`VAULT_ROOT=/home/daveops/Code/Personal/obsidian`

## Capture routing

| Intent | Destination |
| --- | --- |
| Unclear / quick dump | `00-Inbox/<Title>.md` |
| Today / running log / "remind me later today" | `01-Daily/YYYY-MM-DD.md` (create or append) |
| Onomondo, work, on-call, production | `02-Jobs/Onomondo/` — pick meetings, on-call, Production Notes, Task Tracking, or Ideas |
| Quaderno or other finite project | `03-Projects/<Project>/` |
| Reusable how-to | `04-Knowledge/How-To/` |
| YouTube script or content idea | `05-Content/DaveOps/youtube/scripts/YYYY/<month>/` |
| Personal / life reminder | `06-Personal/<Title>.md` |

Titles are human-readable. Use spaces. Do not invent tags unless the template already has them.

### Daily notes

Path: `01-Daily/YYYY-MM-DD.md`

If the file exists, append a timestamped bullet. If it does not, create:

```markdown
# YYYY-MM-DD

- HH:MM — <reminder or log line>
```

Use local date and time.

### YouTube scripts

1. Copy `$VAULT_ROOT/05-Content/DaveOps/youtube/Script Template.md`.
2. Put it under `05-Content/DaveOps/youtube/scripts/YYYY/<month>/`.
3. Use `horizontal/` or `vertical/` only when the user specifies format.
4. Keep frontmatter (`date`, `tags`) and sections: Titulo, Descripcion, Intro, Desarrollo, Conclusion, Link.
5. Fill `date` as `DD-MM-YYYY`.
6. Raw ideas with no script yet go in that year's `ideas/` folder or Inbox.

### Content month folders

DaveOps scripts use Spanish month directory names:

| English | Folder |
| --- | --- |
| January | `enero` |
| February | `febrero` |
| March | `marzo` |
| April | `abril` |
| May | `mayo` |
| June | `junio` |
| July | `julio` |
| August | `agosto` |
| September | `septiembre` |
| October | `octubre` |
| November | `noviembre` |
| December | `diciembre` |

Create the year/month folder if it is missing. Link it from the scripts `Index.md` only when adding a new year or month area.

## Retrieve recipes

### Videos in a month

Example: "what videos did I make in August?"

1. Resolve year (default: current year) and month folder (`agosto`).
2. List `$VAULT_ROOT/05-Content/DaveOps/youtube/scripts/<year>/<month>/` including `horizontal/` and `vertical/` if present.
3. Skip `Ideas.md` and files under `ideas/` unless the user asks for ideas.
4. From each script, take `## Titulo` (or the first heading) and `date` frontmatter.
5. Reply with a short list of titles, dates, and vault-relative paths.

### Work / on-call / project / how-to

Start at the area `Index.md`, then list or grep only that tree. Prefer titles and a one-line summary per hit.

### Ambiguous query

Search `Index.md` files first, then grep the whole vault excluding `.obsidian/` and `90-Media/`. Say when nothing matches.

## Write style

- Practical and concise.
- Headings + bullets.
- Wiki-links (`[[path|label]]`) when connecting related notes you actually opened.
- Do not add templates beyond the YouTube script template.

## After a write

Tell the user:

1. Vault-relative path
2. What was captured
3. That they can say "move it to …" if the folder is wrong
