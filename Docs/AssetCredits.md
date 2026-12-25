# Asset credits

Every third-party or generated asset in `Game/` needs a row before it is committed. Confirm anything marked **Check** before the game is released or sold.

| Asset | Source | License | Status |
| --- | --- | --- | --- |
| `Assets/Characters/Frog/GroundAnimations.tres` | Crouch and slide posed in Blender on the Newfie rig from the frog's landing pose using `Tools/pose_frog_ground.py` | Same as the frog animations | Check |
| `Assets/Characters/Frog` model | Generated with Meshy, edited in Blender | Depends on the Meshy plan used | Check |
| `Assets/Characters/Frog/FrogNewfie.glb` and its `FrogNewfie_*.png` textures | Body and sweater generated with Meshy; hat and chin strap modelled and painted by our own Blender scripts, keeping the outline of FrogHero's hat; eyes, jaw, skin weights and texture baking done in Blender. Rig and 30 clips from FrogHero. | Meshy plan and original frog animation terms | Check |
| `Assets/Characters/Frog/FrogSweater_Color.png`, `FrogHat_Color.png` | Calmer sweater and hat pictures: the sweater is a recolor, the hat and strap are painted by `hat_and_strap.py` | Meshy plan and original frog animation terms | Check |
| `Assets/Characters/Frog/FrogSkin_*.png`, `FrogSkin.gdshader`, `FrogSkinMaterial.tres` | Made for this project in Blender and Python, over the Meshy body's painted colour | Same as `FrogNewfie.glb` | Check |
| `Assets/Enemies/Stapler/Stapler.glb`, `Assets/Enemies/DeskFan/DeskFan.glb`, `Assets/Enemies/CoffeeMachine/CoffeeMachine.glb` and their textures | Concept and models generated with Meshy from our own written descriptions; cut up, trimmed and baked in Blender by `build_office_robot.py`; the fan's cage and blades modelled for this project | Depends on the Meshy plan used | Check |
| `Assets/Materials/HarbourWater.*`, `Scenes/Levels/StormSky.gdshader` | Written for this project | Project's own work | OK |
| `Assets/Props/Wharf/*.glb` and their textures (15 props; `Barrel.glb` has its own row) | Concepts and models generated with Meshy from our own written descriptions, one shed sheet guided by a visitor photo that is not stored; trimmed and baked in Blender by `build_prop.py` | Depends on the Meshy plan used | Check |
| `Assets/Props/Wharf/Barrel.glb` | Made by our own Blender script, `SourceAssets/Props/Wharf/scripts/build_barrel.py`; wears `WharfBoards.png` | Project's own work, except the board sheet below | OK |
| `Assets/Materials/WaterWeb.png` | Drawn by our own script, `SourceAssets/Props/Wharf/scripts/paint_water_web.py` | Project's own work | OK |
| `Assets/Props/Wharf/*Panes.glb` (4 window sets) | Made by our own Blender script, `SourceAssets/Props/Wharf/scripts/build_windows.py` | Project's own work | OK |
| `Assets/Props/Wharf/Dressing*.glb` (ropes, nets, flags) | Made by our own Blender script, `Tools/build_wharf_dressing.py` | Project's own work | OK |
| `Assets/Props/Wharf/BigShed.glb` and its texture | Concept and model generated with Meshy from our own description and our own `Docs/LevelConcepts/wharf.png`; trimmed and baked in Blender by `build_prop.py` | Depends on the Meshy plan used | Check |
| `Assets/Props/Wharf/{BigShedSkin,BigShedPanes,RedShedSkin}.glb`, `Assets/Materials/{WoodMask,TinMask,WetMask}.png` | Made by our own scripts, `build_shed_skin.py` and `paint_masks.py` | Project's own work | OK |
| `Assets/Props/Shore/*.glb` (3 cliffs, sea rock) | Made by our own Blender script, `SourceAssets/Props/Wharf/scripts/build_cliffs.py` | Project's own work | OK |
| `Assets/Props/Wharf/FishBox_Hand.png`, `Assets/Props/Wharf/*_Shade.png`, `Assets/Materials/HandMask.png` | Baked and painted by our own scripts in `SourceAssets/Props/Wharf/scripts/`, from the Meshy models and the painted boards below | Project's own work |
| `Assets/Materials/WharfBoards.png`, `Assets/Props/Wharf/WharfBoards.scn` | Six boards drawn by Meshy from our own fish box painting (`SourceAssets/Props/Wharf/PROMPT_boards.md`), laid by `Tools/build_wharf_boards.gd` | Same Meshy terms as the wharf props | OK |
| `Assets/Materials/{Planks,WarmPlanks,Clapboard,WetMetal,Shingles,Rock,CliffPaint}.png` | Painted by our own script, `SourceAssets/Props/Wharf/scripts/paint_boards.py` | Project's own work | OK |
| `Assets/Enemies/Lookout/Lookout.glb`, `Assets/Enemies/Stamper/Stamper.glb` and their textures | Concept and models generated with Meshy from our own written descriptions; cut up, trimmed and baked in Blender by `build_lookout.py` and `build_stamper.py`; lids and eye of the Lookout modelled for this project | Depends on the Meshy plan used | Check |
| `Assets/Props/Platforms/{Dory,Woodpile,Chimney,Mattress}.glb` and their textures | Concepts and models generated with Meshy from our own written descriptions and our own `Docs/LevelConcepts/wharf.png`; trimmed, fixed and baked in Blender by `build_platform.py` | Depends on the Meshy plan used | Check |
| `Assets/Props/Platforms/{Crate,Pallet,CableSpool,CargoPlatform,BarrelRaft,RailCart,RailTrack,PlankSwing,SwingBeam,NetTrampoline,Tire,CrackedCrate}.glb`, `PaintedBuilt.*` | Made by our own Blender script, `build_simple.py`, after our Meshy concept sheets | Project's own work | OK |
| `Assets/Props/Platforms/LobsterPot.glb` | The wharf lobster pot, resized by `build_simple.py` | Same as the wharf props | Check |
| `Assets/Props/Rewards/Accordion.glb` and its texture, `Assets/Materials/Accordion*` | Concept and model generated with Meshy from our own written description, after instrument photos the developer showed (not sent, not stored); trimmed and mirrored in Blender by `build_accordion.py`; shaders written for this project | Depends on the Meshy plan used | Check |
| `Assets/Props/UglyStick/UglyStick.glb` and its textures | Concept and model generated with Meshy from our own written description; trimmed and baked in Blender by `build_ugly_stick.py`; beater modelled for this project | Depends on the Meshy plan used | Check |
| `Assets/Enemies/Clocker/Clocker.glb` and its textures | Concept and model generated with Meshy from our own written description; cut up, trimmed and baked in Blender by `build_clocker.py`; dial and eye modelled for this project | Depends on the Meshy plan used | Check |
| `Assets/Enemies/Lobster/Lobster.glb` and its textures | Concept and model generated with Meshy from our own written description; cut into moving parts, trimmed and baked in Blender by `SourceAssets/Enemies/Lobster/scripts/`; eye, sliding arm sections and cables modelled for this project, shader written for this project | Depends on the Meshy plan used | Check |
| `Assets/Characters/Frog/RunIdleAnimations.tres` | Run, idle, step dance and ugly stick tune written as numbers for this project in `build_run_idle.py`; finger poses from the frog's `Landing` clip | Same as the frog animations | Check |
| `Assets/Characters/Frog/IdleAnimations.tres` | Generated by `Tools/build_idle_animation.gd`, starting from a pose in the frog's `Landing` clip | Same as the frog animations | Check |
| `Assets/Characters/Frog/FaceAnimations.tres` | Posed in Blender for this project in `NewfieFrog_Faces.blend`; converted by `Tools/convert_blender_actions.py` | Own work | OK |
| `Assets/Characters/Frog/ActionAnimations.tres` | Posed in Blender in `NewfieFrog.blend` and `NewfieFrog_Jump.blend`, starting from poses in the frog's own clips; converted by `Tools/convert_blender_actions.py` | Same as the frog animations | Check |
| `Assets/Characters/Frog/SwingAnimations.tres` | Swing, catch and leap, written as numbers for this project in `swing_clips.py` in `NewfieFrog_Swing.blend`, on top of the jump file, whose poses start from the frog's own clips; converted by `Tools/convert_blender_actions.py --swing` | Same as the frog animations | Check |
| `Assets/Characters/Frog/FrogTongue.glb`, `TongueMaterial.tres`, `MouthMaterial.tres` | Modeled for this project in Blender, in `FrogTongue.blend`; the stand-in mouth and its material are no longer used | Project's own work | OK |
| `Assets/Characters/Frog/FrogGameCube.glb`, `FrogGameCube_Body.png`, `FrogGameCube_Outfit.png` | Modeled and painted for this project in Blender, in `FrogGameCube.blend`. The head shape was sampled from FrogHero; the rig, skin weights and 30 clips are FrogHero's. No punk source used. | Same as FrogHero and the frog animations | Check |
| Frog animations | Mixamo-style rig; clips came with the Meshy export | Unknown | Check |
| `Assets/Characters/Frog/Punk.glb` | Meshy modular meshes assembled and skinned in Blender. Rig and 30 clips reused from FrogHero. | Meshy plan and original frog animation terms | Check |
| `Assets/Characters/Frog/PunkParts` | Separate untextured Meshy mesh exports | Depends on the Meshy plan used | Check |
| `Assets/Characters/OrcaGirl/OrcaGirl.glb` and its texture | The developer's own character and model sheet; model generated with Meshy by the developer; sweater, sleeves, hands, paint, skeleton and clips made for this project in Blender and Python by `SourceAssets/Characters/OrcaGirl/scripts/` | Depends on the Meshy plan used | Check |
| `Assets/Characters/DreamAnt` | Generated with Meshy | Depends on the Meshy plan used | Check; no longer the hero |
| `Assets/Effects/Pieces.gdshader`, `Assets/Effects/Shapes.gdshader` | Written for this project. The star outline follows Inigo Quilez's published distance formula | Project's own work | OK |
| `Assets/Audio/Sfx/*.wav` | Synthesized for this project from noise and sine waves by `Tools/make_sfx.py`; no recordings or samples | Project's own work | OK |
| `Assets/Audio/Sfx/swing_*.wav`; `SourceAssets/Audio/swing_demo.wav` | The same: synthesized by `Tools/make_sfx.py`. The demo is a recording of the game playing those sounds | Project's own work | OK |
| `Assets/Props/Pieces/` Jigger, Pulley, Killick, House*, Cellar*, Lighthouse, Iceberg*, Wheelbarrow `.glb` and `*_Color.png`, and their `*Painted.tres` | Concepts and models generated with Meshy from our own written descriptions; repaired, trimmed, baked and recolored by our own scripts in `SourceAssets/Props/Pieces/scripts/` | Depends on the Meshy plan used | Check |
| `Assets/Props/Pieces/` CompanyMetal*, CraneArm, PoleBracket, BeamBracket, LinePosts, HookRope `.glb`, `Assets/Materials/CompanyEnamel.*` | Made for this project in Blender by `build_metal.py` | Project's own work | OK |
| `addons/csg_blockout` | Third party | `LICENSE` in the folder | Check it before release |
| `Assets/Styles/Cartoon/*.png` | Made by `Tools/paint_cartoon.py`: cleaned copies of the game's own textures with the same names, plus `Marks.png` drawn by the script | Same as each original | Style test only |
| `addons/terrain_3d`, `demo` | Third party; `demo` appears to be Terrain3D's sample project | See the addon | Check |
| `addons/sky_3d` | Third party, including moon and Milky Way textures | See `ThirdParty.md` and texture licenses in the folder | Check |

Generated images used only as concept art stay in `Docs/` and are not game assets.
