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
- `plugin/`: the current plugin source. Claude Code installs from here.
- `.claude-plugin/marketplace.json`: makes this repo a Claude Code plugin marketplace.
- `latest.json`: the current version, which the plugin checks to suggest updating. Only the version number is read; see *Releasing a new version*.
- `usage/`: the opt-in usage note page.
- `inline-images/`: pictures the plugin shows inline (below).
- `tools/`: release checks.  

## Releasing a new version

1. Replace `plugin/` with the new version, and bump `version` in `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
2. Update the version on the landing page (`index.html`).
3. Zip the contents of `plugin/` and replace `download/story-mapping-claude-plugin.zip` with it.
4. Update `latest.json`: the new `version` and today's `date`. The plugin reads only the version number from this file to tell people a newer version is out; no other text from it reaches Claude, so nothing on the web can tell Claude what to say (Anthropic's Software Directory Policy, 2F). People read what's new in `plugin/README.md`: the update note links straight to its `### What's new in <version>` heading, so keep that heading exactly. Write it friendly and funny, in Jeff's voice, e.g. *"Lots of little changes to the evidence board because Jeff is annoyingly particular."* (`whats_new` can stay in `latest.json` for your own record; the plugin ignores it.)
5. Run `python3 tools/check_inline_images.py`. It fails if any picture the plugin refers to has no hosted copy in `inline-images/` (people would see a broken picture). Copy the missing `.webp` from `plugin/shared/images/inline/`.
6. Update the `Plugin version:` line at the top of `usage/apps-script.gs` (and its copy, `plugin/shared/web/usage-apps-script.gs`), so the script pasted into the usage sheet shows which release it came with. Do this even when the script itself didn't change.

The download link never changes, so the page always hands out the current version.

## License

The plugin and everything in this repo are © 2026 Jeff Patton, licensed under [Creative Commons Attribution-NonCommercial 4.0 (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). You may share and adapt it with credit, for non-commercial purposes. For commercial use, ask Jeff.
