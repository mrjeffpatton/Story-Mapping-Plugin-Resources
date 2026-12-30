# Security notes: Story Mapping plugin, secure edition

Version 0.19.1-secure. For the person reviewing this plugin before it's allowed in.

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
31601c0ebed3b358f0499501a555b6156a6ee25b2e10e7c57279c2ce687009c6  .claude-plugin/plugin.json
be4a51409ffa30efc563730b691c524995d23e3128c95cb725b6a6fcea1d3e56  LICENSE
ad983987a3a04a8b4d5261efd26437b11185ec31190efd14c10d7bf9e22c6ec4  README.md
9a7075b658e69585d7297136758de984cbc13690b03e34b48042fa2e69fc4c7e  shared/art-style.md
9884ca5da705dc1706604931df85846818a1d7d6dac15ed26f26a22c86b7c7b9  shared/book-guide.md
8c4373c2e3c41e0a31d93151911c63b6bd5cc44593ac40d110d5fcb0e01cba21  shared/core-principles.md
52ce1024f1e680f8170ed4c4b3eee48fe4ffe2b322fd1c5da6629a5054854af0  shared/examples/clinic-booking.comic.html
684b2ab0eb10eed30799682c24b759e5516312ed9a08bff236ad21b710662127  shared/examples/clinic-booking.storymap.md
ca6b417f985be10e58478654b57a4a27e8f418bf9d5a8d841f3332b5fd766273  shared/explanations.md
0e359cb82d51eee35724dff778f5514a9cf3e4da6778038c472265f846e1df67  shared/images/evidence-board.webp
a4c10ebc68a066ed3c31968148d67b67bfc3a19e17b1c66d7f7f2b0f317fbdb6  shared/images/example-board-miro.png
5ab1c5a1aa6db1a29c5b83d32b3487fa5600cc6b266d9b6fa05ee9244cfaf81a  shared/images/example-board-webpage.png
fc034a5ad8630d0c4c95fbb22d405f787624b04742246348ffff0f61101d2424  shared/images/example-board-whiteboard.png
90a2ad0ed4cec475cb23929df28f8cd63b76f2d8e3f590d8ac25021147957670  shared/images/example-board-whole.png
c2c80cf6fea8858c8d252477aabfc228a707de8e8dc6f0c3855665ef97cba726  shared/images/hypothesis.png
25651cf63bb05753ce6e86a1aa8db6f40cbe1a40eaae10d4d65a4147ab5eb583  shared/images/inline/design-comic.webp
41efcbc9bacaa4e2194041e33d056694605484a0d428b4f70d2f5916fe2b3cc0  shared/images/inline/evidence-board.webp
449c9798ef6c4c9df7c30f0eae5b9d6f5117b4133830eb618b1ae1b0dea44135  shared/images/inline/example-board-miro.webp
dfb66f108f81bd059205f15e4fdb64a05601455350d4547b09b1e5e3f0f02ec4  shared/images/inline/example-board-webpage.webp
89b0cb5f1d7679a39fdb0425f970f950a28895efd818a44484920f1e5469838c  shared/images/inline/example-board-whiteboard.webp
2db7ce678e54b23feb87c2eb3c124b17cf0e3b8f89331a64adc58cbf6d8ab589  shared/images/inline/example-board-whole.webp
a91c9abe91deb52b05c5a4329a88c2eb2c8a48082aad42284c8857d5acdf73f8  shared/images/inline/expanded-step.webp
8a1b01e49e93e97c1daee396abacf78beb76d078d86d3638c61844eb9beb5ebe  shared/images/inline/flat-backlog-vs-map.webp
961dff3423ee40f524787c560257b067f095dd5e32be1db5211a3127e6217186  shared/images/inline/hypothesis.webp
a5bccfe794e70c7c605df59fd102da08e603bc9cb23acca24c2a18a5eb27f488  shared/images/inline/journey.webp
729b2721cbddb268a22434c0dbfdc4f4c844e6ec64858930bc8b67c720cbd9b5  shared/images/inline/measures.webp
c2ae5753754bde89f86b7336cd40db41af5148b56cf1093842e261ff9789ba09  shared/images/inline/mona-lisa.webp
b2c5146a51926e9a18c28006e9caad912c98295212ee000986f2067bb929ed28  shared/images/inline/opportunity-epic-canvas.webp
330a2894ac3d245df4ab4c530bb1c6d10674dd2b8bd6c810148dd6bd2b272637  shared/images/inline/release-slices.webp
9f5155e480c310be3f8b96940f5e5a982800088b2ca898c01327c28fcac56fba  shared/images/inline/risks-panel.webp
cc05986451c7867ab08c8b8c7e7d0ce8118ca08e1c35d721cde0cc59be993f58  shared/images/inline/shape-of-a-map.webp
970027a7afbb7e825e3d80f24d17b92966e5ea1cfa9802648b48a5cd126fa1e5  shared/images/inline/team-at-the-wall-sketch.webp
cb4dbdf2ba8196a01fb224aa5151712fd4e3dbc52379a80cf207d6e633cd7bdc  shared/images/inline/type-profile-persona.webp
e6866d521b627cdb73f66d996cb28ecb7dfd1564f847783f472b5a2a00451949  shared/images/opportunity-epic-canvas.png
0298e09e95316a634c5b65ff3ef722939d4458ae2f7bba6d8a1a77a1abc71ab5  shared/images/placeholders/design-comic.png
783bb8ca44a8e46c4faee7c5d9926a14b3d2d0b121690a1c2effd4dae763ee35  shared/images/placeholders/expanded-step.png
394c38094aa4cef018c909471352f858257b51b0c5159c22547da57d40007ab9  shared/images/placeholders/flat-backlog-vs-map.png
5772878bdc6ff1c97346f3abbf406024b682fc9dae94bac38ef2999b574f40a6  shared/images/placeholders/journey.png
15227b73f3eec0ebf36f35658decbd41b57eab4dcf27caaf1adfecfe45f9adf8  shared/images/placeholders/measures.png
32f2cc11f9ded23a29df7486b7b7ed921b45b6907c065cd8df298fac27fa3d1a  shared/images/placeholders/mona-lisa.png
880708e4755a58be45c81f1389918f596490206dfb21bdb977e34cbe7923887b  shared/images/placeholders/risks-panel.png
bac28cacc970fb70b8ce7908984b0424bc5b9fe579695f4411e47fbee8a56933  shared/images/release-slices.png
b0080f6304dbb03d53f5280965b108c8460866e3a2764a888d244d49be92611c  shared/images/shape-of-a-map.png
a5712240b6fbbc6fec4763fc70ab2ad8332726d0aecdd7df251cc653808a381a  shared/images/stick-figures/group.png
8d76fb18f2c57c1ffa9df6dd9b062bd24065726da4c34517daea46259b7a574f  shared/images/stick-figures/person-1.png
6be32e7010af98360b54f8c4f6bdb80d7d3aae49e83c8117c09097945462273c  shared/images/stick-figures/person-2.png
1c22c93d9d65f9b32e8113cb0f3865283c1e162e28ff713b7b90f4d37dee382a  shared/images/stick-figures/person-3.png
b7bcb5548a8a55ad6e78159f36f76f9799830dd7b0254ae86bbb1fbb00668d09  shared/images/team-at-the-wall-sketch.png
1075e10af1d19c959e1b1488c44a8ae79d57b39982df5bbc52c4e152b206dd57  shared/images/type-profile-persona.png
798eb73b01448424b2e3f52ae2c4d099f428238259a0961ff781dcb0ac11750e  shared/pen-style.md
f7804aeb134a5888af9cdedde68979b36ee60a8322e9439e6d84a69e18217254  shared/scripts/jeff_figures.py
992af196eef5722fb7a9fd12c2dc805dde30abcfe6876bff2bfdf1fec8e20717  shared/scripts/picture_page.py
65227b89cf9e368e16725fc71b2d1bd62013285c77e2b4c6945d13a8d2ca3526  shared/scripts/render_map.py
c43d0fecd76053f89a50b8dc7f6e8e394de40489efb79a7567fae04045a90918  shared/scripts/tracker.py
ed6fe74da6609e25bb47e97befa6bacdc2afc9b2359bfd7d044c56b19d8397b7  shared/story-mapping-concepts.md
48cb52dfd7a76f38fadfe08d46cea998f3f95d98cb5157bceed19e06a2f0460d  shared/storymap-file-format.md
23c6ba16ee7bca087d329e1dd8e54b58b41046d54d2906aada55b59c3ec3ec4c  shared/templates/storymap-template.md
19a0d4206f6426cc8e0a5cc845ae107a38ff88528bf987d53253c9552569cbf5  shared/visuals.md
4f670b6b4a8a6720a85ed934c51847f9927b7d19ae5c75ed102a39e9a7c5106d  skills/build-the-backbone/SKILL.md
0bb8ef82c20e15577f1a473660c179e009ec0c306433ff7e5f88b066436734e0  skills/envision-the-experience/SKILL.md
c612af9a9218ccac896defe7eeb2361167e94850509c580bdbf633c83cffa2b4  skills/envision-the-experience/references/visual-formats.md
2acac5c31aca943345f88522b309ce7391145e50ae6dc8219d744906d58b3fc2  skills/expand-the-map/SKILL.md
359d8943c1fe035e300b439d532c27328378304189f13ee7a66b71babaca12b9  skills/explore-possible-solutions/SKILL.md
23df2c7cc0555f14ba1f7dcec8dc44f8c3ce86c4af9b9783431a2e28dce719a4  skills/explore-possible-solutions/references/ideation.md
8273fe8a6358bcb142c87726c124ea340cab79c12fb962527873cc5f6cc71961  skills/frame-the-story/SKILL.md
6c18f386f08977f88bc45edfce2ee900c53234d3c0f0b1a8948ef9eb4a3c3264  skills/frame-the-story/references/opportunity-epic-canvas.md
43dfdcceca0d51e6d3bc0824cef70d9269c74d1abc12644ba477a9b0744d4b36  skills/identify-metrics/SKILL.md
e279ef92f974c373ecc5d5145939b1d051f2787ecd2fc6edede2084016ae207f  skills/map-todays-journey/SKILL.md
8d86d59550710397b3f1889f78b9aaba31aa6fa3e1e5f8c7cdbd5dae138dbbb2  skills/orientation-map/SKILL.md
44d70c1717c3738a1dcdd1106c3ab2ebc30ef7885afb653ab27d0f2f3c33a861  skills/plan-development-strategy/SKILL.md
2dddb129c1db2ab733cd0e01dd82aa3a1a5cc8623896d1c98d7b78f756763679  skills/plan-development-strategy/references/development-strategy.md
34d2020710fe615e0309c5a03368b54c9302485b9341c0fd901867b6a514ff75  skills/prototype-a-release/SKILL.md
d1edcea6155d69787b1cbe0cad9e70812d440637a21922d7c257ea9e06529436  skills/release-and-learn/SKILL.md
706aff6643523ee9c3dab3d66788238a9a44ffa2dd4b0ee426b379dcfd1a034f  skills/send-to-delivery/SKILL.md
a0b417427e91c362c909bfd8e9cf38bc78721c0e85827e29aec312b09ddfb95e  skills/send-to-delivery/references/stories-for-delivery.md
6831c54a106a96abd0fee6ea56b385ad065611b8c349960a881a57b2e0344447  skills/share-to-whiteboard/SKILL.md
f7528a168382292b2a940e05a56a3146807b7f751c31b56abf361deb2a061806  skills/share-to-whiteboard/references/whiteboards.md
6a13d18807ecb02a13b4054da11fa6dcd9b518a891a0aa783b5454c1d5b5cc5b  skills/slice-release-strategy/SKILL.md
c06311e6c338a286c5fa0a747300ad70984e3cf8e4fd1d977ed57e7feeeced9a  skills/slice-release-strategy/references/release-strategy.md
af0614f03b30c8d7892be62958455299239eb40af74e383b3dcc7acef72cfb2c  skills/story-mapping-guide/SKILL.md
c123d2d4875151d2e36ef239b0679fb1b57f32dbb294ebd91ec62395b58fdf43  skills/story-mapping-guide/references/tour.md
ae83581d73df3063c1eee8372740814381001b1dbd2dfea640afdd1000cb4f31  skills/test-risky-assumptions/SKILL.md
dbf6e4fa1db6fc205a0ea4a516487d1041d45aed828a9223427e20fdedfbf9c0  skills/test-risky-assumptions/references/risk-and-testing.md
f80abdc5385f174b1d3a8ecc17102a08c706969996eb07c3f8129f87d85cea67  skills/understand-users/SKILL.md
7b6e4cfa540baff4fdfc379312490285d2612c7df7012cf3b2da00a67c5802b6  skills/understand-users/references/user-models.md
```

(This file isn't in its own list.)
