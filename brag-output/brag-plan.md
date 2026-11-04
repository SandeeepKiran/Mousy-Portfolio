# Brag plan: Mousy Portfolio

## Rubric
- **What is it:** Sandeep Kiran's portfolio site, where every git branch is a complete design and one word in `live.txt` picks the design that is live.
- **Who is it for:** recruiters and peers who visit (the site), and Sandeep, who can try a new look without touching the live one (the machinery).
- **What sets it apart:** one site, many looks. Every branch is live at its own address; a deploy rebuilds all of them.
- **Most impressive claim:** change one word in `live.txt` and the site updates in about a minute (README).
- **Visual hook:** the live design "david": a cream desk scene that tilts away and uncovers a blue hologram that scans 000 to 100.
- **Real UI to show:** the real `david` page (its own HTML, CSS and JS, driven by scroll), the project grid with the "Your next project" card, stills of `jonny` (3 themes) and `MousyGenshinPreview`.
- **Tone:** default: punchy, playful, clean. Uses the david palette (cream, ink, orange, navy, hologram blue) and its fonts (Urbanist, Silkscreen, Space Mono).
- **Share caption:** see `share-copy.txt`.

## Angle
"One portfolio. Many looks." Start on the live design in action, then pull back to show that it is one of several designs, and that one word switches between them.

## Storyboard (1920x1080, 30 fps, 21.5 s)
| # | Time | Scene | On screen |
|---|---|---|---|
| 1 | 0.0-2.5 | Hook | Cream. "One portfolio." rises; navy pixel tag "MANY LOOKS" stamps in; three tiny design thumbnails pop in a row. |
| 2 | 2.5-7.6 | Reveal: live look `david` | Browser window rises with the real site. Tag types "QA MANAGER". Scroll: hero tilts away, hologram scans 000 to 100, three cards appear. Captions: "The live look is called david." then "Scroll, and he turns into a hologram." |
| 3 | 7.6-11.0 | Projects | Scroll to "Selected Projects". Cursor hovers the dashed "Your next project" card. Caption: "Five real projects. One open slot for yours." |
| 4 | 11.0-15.0 | One site, many looks | Three windows fan in: `david` (live), `jonny` (cycles dark, light, mondstadt), `MousyGenshinPreview`. "Every branch is a design." / "And every branch is live." |
| 5 | 15.0-18.4 | live.txt | Editor card: `live.txt` says `jonny`; cursor selects it, types `david`, clicks Commit. Mini browser flips from jonny to david. "Switch looks by editing one word." / "The site updates in about a minute." |
| 6 | 18.4-21.5 | Outro | SK logo, "Mousy Portfolio", tag "OPEN SOURCE · AGPL-3.0", sandeeepkiran.github.io, repo path. |

## Sound
Synthesized in `work/music.py`: warm 110 BPM groove in C major (Fmaj7, G6, Em7, Am7), soft kick, shaker, plucked arpeggio, round bass. Effects use the same key and reverb: airy whooshes on scene changes, soft plucks on clicks, quiet keyboard ticks, a bell chord on the logo. Music fades in under the hook and out at the end.

## Privacy
No email, phone or address on screen. The jonny stills have the email link blurred. The david page shows the email only as icon links (no text).
