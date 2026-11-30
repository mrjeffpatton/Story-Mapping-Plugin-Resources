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
- `usage/`: the opt-in usage note page.
- `inline-images/`: pictures the plugin shows inline (below).

## Releasing a new version

1. Replace `plugin/` with the new version, and bump `version` in `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
2. Update the version on the landing page (`index.html`).
3. Zip the contents of `plugin/` and replace `download/story-mapping-claude-plugin.zip` with it.

The download link never changes, so the page always hands out the current version.

## License

The plugin and everything in this repo are © 2026 Jeff Patton, licensed under [Creative Commons Attribution-NonCommercial 4.0 (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). You may share and adapt it with credit, for non-commercial purposes. For commercial use, ask Jeff.
