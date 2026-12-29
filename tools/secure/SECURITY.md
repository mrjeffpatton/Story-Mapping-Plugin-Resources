# Security notes: Story Mapping plugin, secure edition

Version {{VERSION}}. For the person reviewing this plugin before it's allowed in.

## The short version

- **The plugin makes no network calls of its own.** There's no code in it that can: no networking library, no hosted pictures, fonts or scripts, no update check.
- **It's instructions plus four small Python scripts.** The skills are Markdown that Claude reads. The scripts use only Python's standard library and run on the files you give them.
- **Its output is local files**, and the pages its scripts make carry a security policy that tells the browser to refuse network requests.

## Usage data, and who it belongs to

The plugin keeps a record of how it's used, for the person using it: which steps ran, when, and how they turned out. They can see it as a dashboard.

- **Where:** `story-mapping-usage.jsonl`, plain text, beside the person's story maps. Until there's a folder, events wait in the computer's temporary folder.
- **What:** event names from a short fixed list, times, a random session id, and the map's file name. Nothing else from the map.
- **Who gets it:** nobody but them. The author gets nothing: the code that sends a copy in the standard edition isn't in this one. There's also no setting for an organization to turn sharing on. That's deliberate. A person can ask for a copy to share, which leaves out the names of their ideas, and send it themselves.
- **Its limits:** they're ordinary files. Anyone who can already read that folder can read them, the same as the story maps.
- **Turning it off:** tell Claude "stop tracking", set `STORY_MAPPING_NO_TRACKING=1`, or delete the files.

## What it doesn't control

Please read this part too. A plugin can't promise these on its own:

- **What people type, and the files they share, go to Claude.** That's covered by your organization's own agreement with Anthropic, not by this plugin.
- **Claude's own tools** (web search, web fetch, connectors) belong to your Claude setup. This plugin tells Claude to ask before searching, to keep search terms general, and to use only connectors that are already there, with a yes each time. Those are instructions, not a lock. **If you need a guarantee, turn off web search and any connectors you don't allow in your Claude admin settings.** The plugin works without them.
- **Pages Claude writes by hand** (UI screens, prototypes) are told to include the same security policy. The pages made by the scripts always do.
- **Links people put in their own map** (to a ticket or a wiki page) show as links on the board. Nothing loads unless someone clicks.

## What runs

| Script | Reads | Writes |
|---|---|---|
| `shared/scripts/render_map.py` | the map file, its `.draft.md` and `.comic.html`, and any picture file the map names | the HTML evidence board |
| `shared/scripts/picture_page.py` | an explanation Claude wrote, and the plugin's own pictures | one HTML page |
| `shared/scripts/tracker.py` | the usage record and the story maps in one folder | the usage record, and a dashboard page |
| `shared/scripts/jeff_figures.py` | nothing | figures for user cards (used by `render_map.py`) |

The board page keeps unsent edits, the chosen voice, and what was last seen in the browser's own storage on that computer. Read-aloud lists only voices installed on the computer: many browsers also offer online voices, which send the words to a speech service, and this edition leaves those out.

## What's different from the standard edition

| Standard edition | Secure edition |
|---|---|
| Checks GitHub for a newer version | Removed. New versions come from Jeff. |
| Sends the author an anonymous copy of the usage record | Removed. The record stays with the person. |
| Offers a usage note on a web page | Removed |
| Loads teaching pictures from a public file host | Pictures are in the plugin |
| Loads comic fonts from Google Fonts | Uses fonts on the computer |
| Can publish the board, comics and prototypes in Claude | Local files |
| Read-aloud prefers online voices | Installed voices only |
| Looks things up while framing | Asks first, and keeps the search general |
| Suggests connecting Miro, Jira, Lovable and others | Uses only what's already connected, after a yes; CSV otherwise |

## Checking it yourself

- Search the folder for `://`. The only address is `http://www.w3.org/2000/svg`, the name of the SVG picture format. Nothing visits it.
- Search the scripts for `import`. Every one is Python's standard library or another script here.
- Open a board with your browser's network panel showing. It stays empty.

Every release of this edition is built by a script from the standard edition, and the build fails if a web address, networking code or a removed feature turns up.

## File checksums (SHA-256)

```
{{CHECKSUMS}}
```

(This file isn't in its own list.)
