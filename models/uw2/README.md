# Ultima Underworld II · Creature models

The collection has 118 smooth models in 100 entries. Each entry groups the characters that share one voxel animation. Named characters have individual models even when they share a sprite in the game.

Choose a smooth model below to download it and open it in Blender. Extract files ending in `.gz` or `.xz` first. These use lossless compression to keep files under the repository's 50 MiB limit. The [manifest](manifest.json) lists each model's animation names and companion files.

The **display** files include voxel poses and colours in UWVC format. The **port** files contain the matching UWVX geometry with colour indices. The .vox extension here means UWVX, not MagicaVoxel. Use the [UWVC reader](../../tools/uwmodels/uwvc.py) to get the colour tables in the order shown for each row.

The published gallery loads smooth models and browser-ready voxel files from the same Git commit on raw.githubusercontent.com. Local builds with `python site/build.py . _site` include those files locally.

The gallery build converts XZ archives to gzip for browser playback. For local use, run `python3 unpack.py` here to extract all compressed files without overwriting existing models. Use the matching display palette for models with extra effects. For example, the CR27 staff and sparks use colour indices 32–34.

These are development assets. Combat review models have eight slots. Where DOS repeats an animation, multiple slots may show the same motion. For example, the generic ghosts reuse idle for stab and secondary. Review versions may share motion between attack slots. The goblins share a centred head and body. CR06 carries a club and repeats one bash across all four attacks. CR07 carries a sword and wears mail, boots and a helmet that comes off during the fall. Browse the [UW2 gallery](https://abedegno.github.io/underworld-models/?kind=uw2) to compare the smooth and voxel models. The gallery uses the same Lethe revision as the Godot pack. The UW1 packing tools only support the first game.

| ID | Smooth models in slot order | Clips per model | Voxels | Stage |
| --- | --- | ---: | --- | --- |
| CR00 | [rotworm](editable/CR00-rotworm.glb), [bloodworm](editable/CR00-bloodworm.glb), [white worm](editable/CR00-white-worm.glb) | 8 | [display](voxels/CR00.uwvc.xz) · [port](voxels/CR00.vox.xz) | Combat review |
| CR01 | [cave bat](editable/CR01-cave-bat.glb), [vampire bat](editable/CR01-vampire-bat.glb) | 8 | [display](voxels/CR01.uwvc.xz) · [port](voxels/CR01.vox.xz) | Combat review |
| CR02 | [Tan giant rat](editable/CR02-tan-giant-rat.glb), [Grey giant rat](editable/CR02-grey-giant-rat.glb) | 8 | [display](voxels/CR02.uwvc) · [port](voxels/CR02.vox) | Combat review |
| CR03 | [flesh slug](editable/CR03-flesh-slug.glb), [acid slug](editable/CR03-acid-slug.glb) | 8 | [display](voxels/CR03.uwvc.xz) · [port](voxels/CR03.vox.xz) | Combat review |
| CR04 | [imp](editable/CR04-imp.glb), [mongbat](editable/CR04-mongbat.glb) | 8 | [display](voxels/CR04.uwvc.xz) · [port](voxels/CR04.vox.xz) | Combat approved |
| CR04-listener | [The Listener](editable/CR04-listener.glb) | 8 | [display](voxels/CR04-listener.uwvc.xz) · [port](voxels/CR04-listener.vox.xz) | Combat approved |
| CR05-liche | [liche](editable/CR05-liche.glb) | 8 | [display](voxels/CR05-liche.uwvc) · [port](voxels/CR05-liche.vox) | Motion draft |
| CR05-morphius | [Morphius](editable/CR05-morphius.glb) | 8 | [display](voxels/CR05-morphius.uwvc) · [port](voxels/CR05-morphius.vox) | Combat review |
| CR05-skeleton | [skeleton](editable/CR05-skeleton.glb) | 8 | [display](voxels/CR05-skeleton.uwvc) · [port](voxels/CR05-skeleton.vox) | Motion draft |
| CR06 | [Unarmoured goblin](editable/CR06-unarmoured-goblin.glb.gz) | 8 | [display](voxels/CR06.uwvc) · [port](voxels/CR06.vox) | Combat review |
| CR06-milenus | [Milenus](editable/CR06-milenus.glb) | 8 | [display](voxels/CR06-milenus.uwvc) · [port](voxels/CR06-milenus.vox) | Combat review |
| CR06-dripper | [The Dripper](editable/CR06-dripper.glb) | 8 | [display](voxels/CR06-dripper.uwvc) · [port](voxels/CR06-dripper.vox) | Combat review |
| CR06-rogwump | [Rogwump](editable/CR06-rogwump.glb) | 8 | [display](voxels/CR06-rogwump.uwvc) · [port](voxels/CR06-rogwump.vox) | Combat review |
| CR07 | [Armoured goblin](editable/CR07-armoured-goblin.glb) | 8 | [display](voxels/CR07.uwvc) · [port](voxels/CR07.vox) | Combat review |
| CR07-borne | [Borne](editable/CR07-borne.glb) | 8 | [display](voxels/CR07-borne.uwvc) · [port](voxels/CR07-borne.vox) | Combat review |
| CR07-freemis | [Freemis](editable/CR07-freemis.glb) | 8 | [display](voxels/CR07-freemis.uwvc) · [port](voxels/CR07-freemis.vox) | Combat review |
| CR07-janar | [Janar](editable/CR07-janar.glb) | 8 | [display](voxels/CR07-janar.uwvc) · [port](voxels/CR07-janar.vox) | Combat review |
| CR10 | [Giant spider](editable/CR10-giant-spider.glb), [Wolf spider](editable/CR10-wolf-spider.glb), [Dread spider](editable/CR10-dread-spider.glb) | 8 | [display](voxels/CR10.uwvc) · [port](voxels/CR10.vox) | Combat review |
| CR11 | [lurker](editable/CR11-lurker.glb), [deep lurker](editable/CR11-deep-lurker.glb) | 8 | [display](voxels/CR11.uwvc.xz) · [port](voxels/CR11.vox.xz) | Combat review |
| CR12 | [snow cat](editable/CR12-snow-cat.glb), [trilkhun](editable/CR12-trilkhun.glb) | 8 | [display](voxels/CR12.uwvc.xz) · [port](voxels/CR12.vox.xz) | Combat review |
| CR12-blackie | [Blackie](editable/CR12-blackie.glb) | 8 | [display](voxels/CR12-blackie.uwvc) · [port](voxels/CR12-blackie.vox) | Combat review |
| CR12-josie | [Josie](editable/CR12-josie.glb) | 8 | [display](voxels/CR12-josie.uwvc) · [port](voxels/CR12-josie.vox) | Combat review |
| CR12-beauty | [Beauty](editable/CR12-beauty.glb) | 8 | [display](voxels/CR12-beauty.uwvc) · [port](voxels/CR12-beauty.vox) | Combat review |
| CR13 | [vorz](editable/CR13-vorz.glb) | 8 | [display](voxels/CR13.uwvc.xz) · [port](voxels/CR13.vox.xz) | Combat review |
| CR14 | [headless](editable/CR14-headless.glb) | 8 | [display](voxels/CR14.uwvc.xz) · [port](voxels/CR14.vox.xz) | Combat review |
| CR15 | [Talorid](editable/CR15-talorid.glb) | 8 | [display](voxels/CR15.uwvc) · [port](voxels/CR15.vox) | Combat review |
| CR15-vorz-ductosnore | [Vorz Ductosnore](editable/CR15-vorz-ductosnore.glb) | 8 | [display](voxels/CR15-vorz-ductosnore.uwvc) · [port](voxels/CR15-vorz-ductosnore.vox) | Combat review |
| CR15-historian | [Historian](editable/CR15-historian.glb) | 8 | [display](voxels/CR15-historian.uwvc) · [port](voxels/CR15-historian.vox) | Combat review |
| CR16 | [ghost](editable/CR16-ghost.glb), [dire ghost](editable/CR16-dire-ghost.glb), [haunt](editable/CR16-haunt.glb) | 8 | [display](voxels/CR16.uwvc.xz) · [port](voxels/CR16.vox.xz) | Combat review |
| CR16-beatrice | [Beatrice](editable/CR16-beatrice.glb.gz) | 8 | [display](voxels/CR16-beatrice.uwvc.xz) · [port](voxels/CR16-beatrice.vox.xz) | Combat review |
| CR16-helena | [Helena](editable/CR16-helena.glb.gz) | 8 | [display](voxels/CR16-helena.uwvc.xz) · [port](voxels/CR16-helena.vox.xz) | Combat review |
| CR16-molloy | [Molloy](editable/CR16-molloy.glb.gz) | 8 | [display](voxels/CR16-molloy.uwvc.xz) · [port](voxels/CR16-molloy.vox.xz) | Combat review |
| CR16-reef | [Reef](editable/CR16-reef.glb.gz) | 8 | [display](voxels/CR16-reef.uwvc.xz) · [port](voxels/CR16-reef.vox.xz) | Combat review |
| CR16-silanus | [Silanus](editable/CR16-silanus.glb.gz) | 8 | [display](voxels/CR16-silanus.uwvc.xz) · [port](voxels/CR16-silanus.vox.xz) | Combat review |
| CR16-trystero | [Trystero](editable/CR16-trystero.glb.gz) | 8 | [display](voxels/CR16-trystero.uwvc.xz) · [port](voxels/CR16-trystero.vox.xz) | Combat review |
| CR17 | [brain creature](editable/CR17-brain-creature.glb) | 8 | [display](voxels/CR17.uwvc.xz) · [port](voxels/CR17.vox.xz) | Combat review |
| CR20 | [great troll](editable/CR20-great-troll.glb), [yeti](editable/CR20-yeti.glb) | 8 | [display](voxels/CR20.uwvc.xz) · [port](voxels/CR20.vox.xz) | Combat review |
| CR20-blog | [Blog](editable/CR20-blog.glb) | 8 | [display](voxels/CR20-blog.uwvc) · [port](voxels/CR20-blog.vox) | Combat review |
| CR20-garg | [Garg](editable/CR20-garg.glb) | 8 | [display](voxels/CR20-garg.uwvc) · [port](voxels/CR20-garg.vox) | Combat review |
| CR20-rawstag | [Rawstag](editable/CR20-rawstag.glb) | 8 | [display](voxels/CR20-rawstag.uwvc) · [port](voxels/CR20-rawstag.vox) | Combat review |
| CR21 | [hordling](editable/CR21-hordling.glb), [despoiler](editable/CR21-despoiler.glb), [destroyer](editable/CR21-destroyer.glb) | 9 | [display](voxels/CR21.uwvc) · [port](voxels/CR21.vox) | Combat approved |
| CR22 | [earth golem](editable/CR22-earth-golem.glb), [ice golem](editable/CR22-ice-golem.glb), [metal golem](editable/CR22-metal-golem.glb) | 8 | [display](voxels/CR22.uwvc.xz) · [port](voxels/CR22.vox.xz) | Combat review |
| CR22-sentinel-868 | [Sentinel 868](editable/CR22-sentinel-868.glb) | 8 | [display](voxels/CR22-sentinel-868.uwvc) · [port](voxels/CR22-sentinel-868.vox) | Combat review |
| CR23 | [fire elemental](editable/CR23-fire-elemental.glb.gz) | 8 | [display](voxels/CR23.uwvc.xz) · [port](voxels/CR23.vox.xz) | Combat review |
| CR24 | [reaper](editable/CR24-reaper.glb), [dire reaper](editable/CR24-dire-reaper.glb) | 8 | [display](voxels/CR24.uwvc.xz) · [port](voxels/CR24.vox.xz) | Combat review |
| CR25-british | [Lord British](editable/CR25-lord-british.glb) | 8 | [display](voxels/CR25-british.uwvc) · [port](voxels/CR25-british.vox) | Combat review |
| CR25-thibris | [Lord Thibris](editable/CR25-lord-thibris.glb.gz) | 8 | [display](voxels/CR25-thibris.uwvc) · [port](voxels/CR25-thibris.vox) | Combat review |
| CR25-umbria | [Lord Umbria](editable/CR25-lord-umbria.glb) | 8 | [display](voxels/CR25-umbria.uwvc) · [port](voxels/CR25-umbria.vox) | Combat review |
| CR26-elster | [Elster](editable/CR26-elster.glb) | 8 | [display](voxels/CR26-elster.uwvc.xz) · [port](voxels/CR26-elster.vox.xz) | Combat review |
| CR26-merzan | [Merzan](editable/CR26-merzan.glb) | 8 | [display](voxels/CR26-merzan.uwvc.xz) · [port](voxels/CR26-merzan.vox.xz) | Combat review |
| CR26-nelson | [Nelson](editable/CR26-nelson.glb) | 8 | [display](voxels/CR26-nelson.uwvc) · [port](voxels/CR26-nelson.vox) | Combat review |
| CR26-nystul | [Nystul](editable/CR26-nystul.glb) | 8 | [display](voxels/CR26-nystul.uwvc) · [port](voxels/CR26-nystul.vox) | Combat review |
| CR26-praecor-loth | [Praecor Loth](editable/CR26-praecor-loth.glb) | 8 | [display](voxels/CR26-praecor-loth.uwvc.xz) · [port](voxels/CR26-praecor-loth.vox.xz) | Combat review |
| CR26-prinx | [Prinx](editable/CR26-prinx.glb) | 8 | [display](voxels/CR26-prinx.uwvc.xz) · [port](voxels/CR26-prinx.vox.xz) | Combat review |
| CR26-zogith | [Zogith](editable/CR26-zogith.glb) | 8 | [display](voxels/CR26-zogith.uwvc.xz) · [port](voxels/CR26-zogith.vox.xz) | Combat review |
| CR26-zoranthus | [Zoranthus](editable/CR26-zoranthus.glb) | 8 | [display](voxels/CR26-zoranthus.uwvc) · [port](voxels/CR26-zoranthus.vox) | Combat review |
| CR27-zaria | [Zaria](editable/CR27-zaria.glb) | 8 | [display](voxels/CR27-zaria.uwvc.xz) · [port](voxels/CR27-zaria.vox.xz) | Combat review |
| CR27-miranda | [Miranda](editable/CR27-miranda.glb) | 8 | [display](voxels/CR27-miranda.uwvc.xz) · [port](voxels/CR27-miranda.vox.xz) | Combat review |
| CR27-altara | [Altara](editable/CR27-altara.glb) | 8 | [display](voxels/CR27-altara.uwvc.xz) · [port](voxels/CR27-altara.vox.xz) | Combat review |
| CR27-lady-tory | [Lady Tory](editable/CR27-lady-tory.glb) | 8 | [display](voxels/CR27-lady-tory.uwvc.xz) · [port](voxels/CR27-lady-tory.vox.xz) | Combat review |
| CR30-lobar | [Lobar](editable/CR30-lobar.glb) | 8 | [display](voxels/CR30-lobar.uwvc.xz) · [port](voxels/CR30-lobar.vox.gz) | Combat review |
| CR30-relk | [Relk](editable/CR30-relk.glb) | 8 | [display](voxels/CR30-relk.uwvc.xz) · [port](voxels/CR30-relk.vox.gz) | Combat review |
| CR30-iolo-ethereal | [Iolo (Ethereal)](editable/CR30-iolo-ethereal.glb) | 8 | [display](voxels/CR30-iolo-ethereal.uwvc.xz) · [port](voxels/CR30-iolo-ethereal.vox.gz) | Combat review |
| CR30-dorstag | [Dorstag](editable/CR30-dorstag.glb) | 8 | [display](voxels/CR30-dorstag.uwvc.xz) · [port](voxels/CR30-dorstag.vox.gz) | Combat review |
| CR30-jospur | [Jospur](editable/CR30-jospur.glb) | 8 | [display](voxels/CR30-jospur.uwvc.xz) · [port](voxels/CR30-jospur.vox.gz) | Combat review |
| CR30-dupre | [Dupre](editable/CR30-dupre.glb) | 8 | [display](voxels/CR30-dupre.uwvc.xz) · [port](voxels/CR30-dupre.vox.gz) | Combat review |
| CR30-geoffrey | [Geoffrey](editable/CR30-geoffrey.glb) | 8 | [display](voxels/CR30-geoffrey.uwvc.xz) · [port](voxels/CR30-geoffrey.vox.gz) | Combat review |
| CR30-iolo | [Iolo](editable/CR30-iolo.glb) | 8 | [display](voxels/CR30-iolo.uwvc.xz) · [port](voxels/CR30-iolo.vox.gz) | Combat review |
| CR30-green-guard | [Green guard](editable/CR30-green-guard.glb) | 8 | [display](voxels/CR30-green-guard.uwvc.xz) · [port](voxels/CR30-green-guard.vox.gz) | Combat review |
| CR30-orange-guard | [Orange guard](editable/CR30-orange-guard.glb) | 8 | [display](voxels/CR30-orange-guard.uwvc.xz) · [port](voxels/CR30-orange-guard.vox.gz) | Combat review |
| CR31-julia | [Julia](editable/CR31-julia.glb) | 8 | [display](voxels/CR31-julia.uwvc.xz) · [port](voxels/CR31-julia.vox.xz) | Combat review |
| CR31-mors-gotha | [Mors Gotha](editable/CR31-mors-gotha.glb) | 8 | [display](voxels/CR31-mors-gotha.uwvc.xz) · [port](voxels/CR31-mors-gotha.vox.xz) | Combat review |
| CR31-syria | [Syria](editable/CR31-syria.glb) | 8 | [display](voxels/CR31-syria.uwvc.xz) · [port](voxels/CR31-syria.vox.xz) | Combat review |
| CR31-guard | [Castle guard](editable/CR31-guard.glb) | 8 | [display](voxels/CR31-guard.uwvc.xz) · [port](voxels/CR31-guard.vox.xz) | Combat review |
| CR31-warrior | [Level 57 warrior](editable/CR31-warrior.glb) | 8 | [display](voxels/CR31-warrior.uwvc.xz) · [port](voxels/CR31-warrior.vox.xz) | Combat review |
| CR32-patterson | [Patterson](editable/CR32-patterson.glb) | 8 | [display](voxels/CR32-patterson.uwvc.xz) · [port](voxels/CR32-patterson.vox.xz) | Combat review |
| CR32-charles | [Charles](editable/CR32-charles.glb) | 8 | [display](voxels/CR32-charles.uwvc.xz) · [port](voxels/CR32-charles.vox.xz) | Combat review |
| CR32-feridwyn | [Feridwyn](editable/CR32-feridwyn.glb) | 8 | [display](voxels/CR32-feridwyn.uwvc.xz) · [port](voxels/CR32-feridwyn.vox.xz) | Combat review |
| CR32-fissif | [Fissif](editable/CR32-fissif.glb) | 8 | [display](voxels/CR32-fissif.uwvc.xz) · [port](voxels/CR32-fissif.vox.xz) | Combat review |
| CR32-ogri | [Ogri](editable/CR32-ogri.glb) | 8 | [display](voxels/CR32-ogri.uwvc.xz) · [port](voxels/CR32-ogri.vox.xz) | Combat review |
| CR32-chirl | [Chirl](editable/CR32-chirl.glb) | 8 | [display](voxels/CR32-chirl.uwvc.xz) · [port](voxels/CR32-chirl.vox.xz) | Combat review |
| CR32-aron | [Aron](editable/CR32-aron.glb) | 8 | [display](voxels/CR32-aron.uwvc.xz) · [port](voxels/CR32-aron.vox.xz) | Combat review |
| CR32-bishay | [Bishay](editable/CR32-bishay.glb) | 8 | [display](voxels/CR32-bishay.uwvc.xz) · [port](voxels/CR32-bishay.vox.xz) | Combat review |
| CR32-bishop | [Bishop](editable/CR32-bishop.glb) | 8 | [display](voxels/CR32-bishop.uwvc.xz) · [port](voxels/CR32-bishop.vox.xz) | Combat review |
| CR32-marcus | [Marcus](editable/CR32-marcus.glb) | 8 | [display](voxels/CR32-marcus.uwvc.xz) · [port](voxels/CR32-marcus.vox.xz) | Combat review |
| CR32-felix | [Felix](editable/CR32-felix.glb) | 8 | [display](voxels/CR32-felix.uwvc.xz) · [port](voxels/CR32-felix.vox.xz) | Combat review |
| CR32-krilner | [Krilner](editable/CR32-krilner.glb) | 8 | [display](voxels/CR32-krilner.uwvc.xz) · [port](voxels/CR32-krilner.vox.xz) | Combat review |
| CR32-ochre | [Pit fighter](editable/CR32-ochre.glb) | 8 | [display](voxels/CR32-ochre.uwvc.xz) · [port](voxels/CR32-ochre.vox.xz) | Combat review |
| CR32-mokpo | [Mokpo](editable/CR32-mokpo.glb) | 8 | [display](voxels/CR32-mokpo.uwvc.xz) · [port](voxels/CR32-mokpo.vox.xz) | Combat review |
| CR32-mokpo-ethereal | [Mokpo (Ethereal)](editable/CR32-mokpo-ethereal.glb) | 8 | [display](voxels/CR32-mokpo-ethereal.uwvc.xz) · [port](voxels/CR32-mokpo-ethereal.vox.xz) | Combat review |
| CR33-nell | [Nell](editable/CR33-nell.glb) | 8 | [display](voxels/CR33-nell.uwvc.xz) · [port](voxels/CR33-nell.vox.xz) | Combat review |
| CR33-nanna | [Nanna](editable/CR33-nanna.glb) | 8 | [display](voxels/CR33-nanna.uwvc.xz) · [port](voxels/CR33-nanna.vox.xz) | Combat review |
| CR33-kintara | [Kintara](editable/CR33-kintara.glb) | 8 | [display](voxels/CR33-kintara.uwvc.xz) · [port](voxels/CR33-kintara.vox.xz) | Combat review |
| CR33-mystell | [Mystell](editable/CR33-mystell.glb) | 8 | [display](voxels/CR33-mystell.uwvc.xz) · [port](voxels/CR33-mystell.vox.xz) | Combat review |
| CR33-mystell-ethereal | [Mystell (Ethereal)](editable/CR33-mystell-ethereal.glb) | 8 | [display](voxels/CR33-mystell-ethereal.uwvc.xz) · [port](voxels/CR33-mystell-ethereal.vox.xz) | Combat review |
| CR34 | [stickman](editable/CR34-stickman.glb) | 8 | [display](voxels/CR34.uwvc.xz) · [port](voxels/CR34.vox.xz) | Combat review |
| CR35 | [gazer](editable/CR35-gazer.glb) | 8 | [display](voxels/CR35.uwvc.xz) · [port](voxels/CR35.vox.xz) | Combat review |
| CR36-lethe | [Lethe](editable/CR36-lethe.glb) | 8 | [display](voxels/CR36-lethe.uwvc) · [port](voxels/CR36-lethe.vox) | Motion review |
| CR37-0 | [Unnamed 0](editable/CR37-0-unnamed-0.glb) | 2 | [display](voxels/CR37-0.uwvc) · [port](voxels/CR37-0.vox) | Motion review |
| CR37-1 | [Unnamed 1](editable/CR37-1-unnamed-1.glb) | 2 | [display](voxels/CR37-1.uwvc) · [port](voxels/CR37-1.vox) | Motion review |

See the [CR31 setup guide](../../port/uw2/CR31/) for Julia, Mors Gotha, Syria, the castle guards and the level 57 warriors in Godot.

## Worms, bats, rats, Lethe and the Ethereal Void

Run `python tools/uw2_fighter_palette.py /path/to/UW2` from the repository root with the original DATA and CRIT directories present. Point the Godot model path at `port`. Use [UnderworldGodot with creature support](https://github.com/abedegno/UnderworldGodot/commit/63015bc08bb835e8d2652a763e35657ebd255096) or a compatible build.

The installer selects colour indices from the local game for CR00 (three worms), CR01 (two bats) and CR02 (two rats). CR36/29 contains Lethe with her Sunblade and Sunshield. CR37 uses a shared colour lookup for six models. The winged skull sits at the root alongside the hound, mouth, fish, bare skull and eye folders. Godot draws the spiral and lightning procedurally.

## Earlier Lethe standalone viewer

The [standalone viewer](lethe/) preserves two voxel versions of the earlier design. From this directory run the following command with Python 3 to extract the compressed models alongside their archives. It skips files that already exist.

```sh
python3 unpack.py
```

Open [lethe/project.godot](lethe/project.godot) in Godot 4.3 and run the scene. Drag to rotate, scroll to zoom, use the arrow keys to change the clip, V to switch resolution, Space to pause and R to reset.

Both versions have eight animation slots and 121 poses. The compact version fits the body and equipment on one grid at 182 cells standing height. The 232-cell version keeps equipment separate. Add the per-frame offsets in [offsets.json](lethe/detail/offsets.json) to the equipment origin before scaling. The viewer uses 58 palette entries including zero. Individual mail links can shift between poses. The larger grids and palette have not been tested in the live game.

## Goblins in Godot

Run `python tools/uw2_fighter_palette.py /path/to/UW2` from the repository root. The installer uses the local game palette and writes the goblin packs to `port/uw2/CR06/0` and `port/uw2/CR07/0`. Set the model path to the absolute path of `port` in a Godot build with the UW2 goblin bindings. Items 73 and 74 use palette 0. Select `model` or `voxel` for 3D playback.

## Talorids in Godot

Run `python tools/uw2_fighter_palette.py /path/to/UW2` to install all three CR15 appearances for item 84. The game needs CR15 support to select them. The gallery shows the underlying colours. Godot blends the nimbus with the scenery and keeps the core opaque.

| Appearance | Folder under `port/uw2/CR15/` | Godot placement | DOS portrait |
|---|---|---|---|
| Shared Talorid | `0/` | Other placements and fallback | GHED 20 |
| Vorz Ductosnore | `153/` | Level 34, object 255 | CHARHEAD 152 |
| Historian | `156/` | Level 33, object 251 | CHARHEAD 155 |

All three use the same DOS sprite and palette. The pink-white nimbus and the dark marking on the Historian’s core are interpretations of the portraits. The four attack clips repeat the same frontal flash.

## Snow Cat and Trilkhun in Godot

Run `python tools/uw2_fighter_palette.py /path/to/UW2` to install the Snow Cat (item 81) in `port/uw2/CR12/0/` and the Trilkhun (item 87) in `port/uw2/CR12/1/`. Use a Godot build with CR12 bindings. The installer also adds three named Trilkhun. Godot builds with named CR12 support select them on level 17. Older builds continue to use the shared Trilkhun.

| Name | Folder under `port/uw2/CR12/` | Object | Markings |
|---|---|---|---|
| Blackie | `53/` | 248 | Silver muzzle and darker shoulders |
| Josie | `54/` | 250 | Fine cheek spots and a narrow bib |
| Beauty | `55/` | 247 | Broad cream bib and dark eye stripe |

All three share DOS portrait GHED 23, palette 1 and the Trilkhun rig. The individual markings are artistic interpretations.

Both cats have a forward-facing head and a 29-joint rig with separate jaw, tongue, paw pads and claws. They share eight clips and one voxel animation with two colour palettes. The DOS secondary attack repeats the stab. For playback, sample the loops over 4, 6 and 5 DOS frames and include the last pose for each five-frame attack and death. The resting paws sit at Y = −0.59 in model space.

## Morphius

Morphius shares the CR05 liche sprite. His portrait inspired the glowing eyes, earrings and blue tunic. The model keeps both arms attached for the overhead blow and claw sweep. Both strikes land on frame four of six. Stab and secondary reuse those two motions.

Run `python tools/uw2_fighter_palette.py /path/to/UW2` to build `port/uw2/CR05/30`. The Godot override targets identity 30 on level 52, object 255. The generic liche and skeleton remain separate.

## Garg

Garg shares the great troll sprite. His portrait inspired the single hoop earring, beard and short tusks. The two punches use five poses each. The last two attack slots share the stone throw, with the stone leaving his hand on frame four.

Run `python tools/uw2_fighter_palette.py /path/to/UW2` to build `port/uw2/CR20/4`. The Godot override targets identity 4 on level 14, object 255. The generic great troll and yeti remain separate.

## Blog

Blog has a rounder belly and a shorter reach than Garg. Both throws release the stone on the fourth pose. His ordinary appearance on level 59 (identity 101, object 255) and his ethereal appearance on level 65 (identity 85, object 248) share the same model.

Run `python tools/uw2_fighter_palette.py /path/to/UW2` to build `port/uw2/CR20/101`. The matching local Godot override loads that folder for both identities and adds a blue outline for identity 85. The gallery displays the ordinary appearance.

## Rawstag

Rawstag shares the great troll sprite with Garg and Blog. His model has a darker beard and violet eyes. Each eye occupies one voxel in every pose. Both stone throws release on the fourth pose.

Run `python tools/uw2_fighter_palette.py /path/to/UW2` to build `port/uw2/CR20/86`. The matching Godot override selects identity 86 on level 69, object 242. Godot draws the blue outline separately. The gallery shows the underlying model.

## Milenus

Milenus uses portrait 15 and the unarmoured goblin sprite. His club follows his right hand through the same seven-frame strike in all four attack slots. The palette installer writes his pack to `port/uw2/CR06/16/`. A compatible Godot build selects it by NPC identity and keeps the standard CR06 model for other goblins.

## The Dripper

The Dripper uses portrait 145. His face was sculpted in Blender on the Milenus rig, retaining the right-handed club grip and all eight animations. The palette installer writes his pack to `port/uw2/CR06/146/`. The compatible Godot build selects him on level 4 at object 222 and falls back to the shared goblin if the named pack is missing.

## Rogwump

Rogwump uses portrait 9 from GHED. His taller crown and narrower jaw were sculpted on the Milenus rig. The palette installer writes his pack to `port/uw2/CR06/147/`. A compatible Godot build selects him on level 4 at object 227, alongside The Dripper at object 222.

## Freemis and Janar

Freemis and Janar share portrait 10 from GHED and Borne’s armoured rig. Freemis has a broader jaw and heavier brow. Janar has a leaner face and more open eyes. Both carry swords and lose their helmets during the fall.

| Character | Installer folder | Godot level | Object |
|---|---|---|---|
| Freemis | `port/uw2/CR07/11/` | 11 | 251 |
| Janar | `port/uw2/CR07/17/` | 12 | 251 |

A compatible Godot build checks the level, object and NPC identity and falls back to the shared armoured goblin if a named pack is missing.

## Borne

Borne uses portrait 2 from CHARHEAD. He shares Rogwump’s facial likeness and carries a sword. The helmet comes off during the fall. The installer writes his pack to `port/uw2/CR07/3/`. A compatible Godot build selects him on level 14 at object 253 and uses the shared armoured goblin if his pack is missing.

## Sentinel 868

Sentinel 868 uses portrait 73 and the ice golem sprite. He folds his arms at rest, and his eyes turn red in the combat stance. All four attack slots use the same right-handed punch. The death animation breaks the body into 104 fragments.

Run `python tools/uw2_fighter_palette.py /path/to/UW2` to build `port/uw2/CR22/74`. The matching Godot override selects identity 74 on level 25, object 230. Other ice golems keep their existing appearance.

## Imps and Mongbats

Run `python tools/uw2_fighter_palette.py /path/to/UW2` to install the three appearances under `port/uw2/CR04/`. A Godot build with CR04 support selects the shared Imp in folder `0` for item 75 and the Mongbat in `1` for item 71. The two share motion with separate colour tables.

The Listener uses folder `145` on level 4 at object 201. His larger ears and lowered claws distinguish him from the shared Imp. The gallery pairs him with CHARHEAD 144 and the original Imp sprite. If the named files are missing, Godot uses the shared Imp.
