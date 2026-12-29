# Story Mapping Plugin Resources

Jeff Patton's Story Mapping plugin for Claude, and the resources it uses.

**Landing page:** https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/
**Download:** https://mrjeffpatton.github.io/Story-Mapping-Plugin-Resources/download/story-mapping-claude-plugin.zip

## Installing

- **Claude app:** download `story-mapping-claude-plugin.zip` and upload it as a plugin.
- **Claude Code:**

      /plugin marketplace add mrjeffpatton/Story-Mapping-Plugin-Resources
      /plugin install story-mapping@story-mapping

## What's here

- `index.html`, `high-five.jpg`: the landing page (GitHub Pages).
- `download/story-mapping-claude-plugin.zip`: the current plugin, zipped. The landing page's download button points here.
- `download/story-mapping-claude-plugin-secure.zip` and `download/SECURITY.md`: the secure edition and its notes for reviewers, built from `plugin/` (step 7).
- `plugin/`: the current plugin source. Claude Code installs from here.
- `.claude-plugin/marketplace.json`: makes this repo a Claude Code plugin marketplace.
- `latest.json`: the current version and a friendly one-line "what's new", which the plugin checks to suggest updating.
- `usage/`: the opt-in usage note page.
- `inline-images/`: pictures the plugin shows inline (below).
- `tools/`: release checks.  

## Releasing a new version

1. Replace `plugin/` with the new version, and bump `version` in `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
2. Update the version on the landing page (`index.html`).
3. Zip the contents of `plugin/` and replace `download/story-mapping-claude-plugin.zip` with it.
4. Update `latest.json`: the new `version`, today's `date`, and `whats_new`. The plugin reads this file to tell people a newer version is out. Write `whats_new` as a short summary that's friendly and funny to read, in two or three short paragraphs separated by blank lines (`\n\n`), never one big block, in Jeff's voice, e.g. *"Lots of little changes to the evidence board because Jeff is annoyingly particular."*
5. Run `python3 tools/check_inline_images.py`. It fails if any picture the plugin refers to has no hosted copy in `inline-images/` (people would see a broken picture). Copy the missing `.webp` from `plugin/shared/images/inline/`.
6. Update the `Plugin version:` line at the top of `usage/apps-script.gs` (and its copy, `plugin/shared/web/usage-apps-script.gs`), so the script pasted into the usage sheet shows which release it came with. Do this even when the script itself didn't change.

7. Build the secure edition: `python3 tools/build_secure.py`. It makes `download/story-mapping-claude-plugin-secure.zip` from `plugin/`, for organizations that can't have a plugin calling out: no update check, counting, hosted pictures or fonts, or online voices. Never edit that zip by hand. If the build stops because some text has moved, update the matching line in the script; if it says NOT RELEASED, something in the build could reach the network. Its rules and security notes are in `tools/secure/`.

The download link never changes, so the page always hands out the current version.

## License

The plugin and everything in this repo are © 2026 Jeff Patton, licensed under [Creative Commons Attribution-NonCommercial 4.0 (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). You may share and adapt it with credit, for non-commercial purposes. For commercial use, ask Jeff.
