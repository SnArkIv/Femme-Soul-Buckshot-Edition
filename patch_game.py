from pathlib import Path
import hashlib
import json
import shutil
import struct
import tempfile

mod = Path(__file__).resolve().parent


def patch_dialogue(edits, script):
    lines = json.loads((mod / "dialogue_ru.json").read_text(encoding="utf8"))
    table = json.dumps(lines, ensure_ascii=False)
    picker = (mod / "dialogue.gd").read_text(encoding="utf8")
    edits["GlobalVariables"] += f"\nconst FEMME_TEXT = {table}\n{picker}\n"

    # Patch the speaker's call sites. The telephone shares some translation keys.
    keys = {
        "RoundManager": ["WAIVER", "WELCOME", "FINAL SHOW1", "FINAL SHOW2", "FINAL SHOW3", "BETTER NOT"],
        "ShellLoader": ["SHELL INSERT1", "SHELL INSERT2"],
        "ShellSpawner": ["DRILL"],
        "HealthCounter": ["CAREFUL"],
        "ItemManager": ["MORE INTERESTING", "ITEMS EACH", "MORE ITEMS", "NO SPACE", "UNFORTUNATE"],
        "DialogueManager": ["INTERESTING"],
        "DefibCutter": ["ARE YOU READY"],
        "EndingManager": ["CONGRATULATIONS"],
    }
    for name, phrases in keys.items():
        code = edits[name] if name in edits else script(name)
        for key in phrases:
            marker = f'tr("{key}")'
            if key not in lines or marker not in code:
                raise ValueError(f"Missing dialogue in {name}: {key}")
            code = code.replace(marker, f'GlobalVariables.femme_line("{key}")')
        edits[name] = code

    def replace_once(name, marker, replacement):
        if edits[name].count(marker) != 1:
            raise ValueError(f"Unexpected dialogue in {name}: {marker}")
        edits[name] = edits[name].replace(marker, replacement)

    for index in range(9):
        replace_once("ShellLoader", f"introductionDialogues[{index}]",
                     f'GlobalVariables.femme_line("intro_{index}")')
    replace_once("RoundManager", 'tempstring = "..."',
                 'tempstring = GlobalVariables.femme_line("after_loss")')
    replace_once("RoundManager", 'ShowText_Forever("...")',
                 'ShowText_Forever(GlobalVariables.femme_line("greeting"))')
    replace_once("HealthCounter", 'ShowText_ForDuration("...", 3)',
                 'ShowText_ForDuration(GlobalVariables.femme_line("last_chance"), 3)')
    replace_once("EndingManager", 'femme_line("CONGRATULATIONS") % [playername]',
                 'femme_line("CONGRATULATIONS") % [str(playername).strip_edges()]')
    spawner = edits["ShellSpawner"]
    start = spawner.index("var text_lives")
    end = spawner.index("var maindur", start)
    edits["ShellSpawner"] = (spawner[:start] +
        'var finalstring = GlobalVariables.femme_line("counts") % [temp_live, temp_blank]\n\t'
        + spawner[end:])


def patch(data, marker, addition):
    if data.count(marker) != 1:
        raise ValueError("Incompatible game script: " + marker)
    return data.replace(marker, marker + "\n\t" + addition)

def build(game, runtime):
    source = game.parent
    exe = runtime / game.name
    counts = {int(d.name):len(list(d.glob("*.png"))) for d in (runtime/"frames").iterdir() if d.is_dir()}
    actor = (mod/"actor.gd").read_text(encoding="utf8")
    lines = json.loads((mod/"lines.json").read_text(encoding="utf8"))
    actor = actor.replace("FEMME_VOICE_BANK", json.dumps(lines))
    captions = json.loads((mod/"captions_ru.json").read_text(encoding="utf8"))
    if captions.keys() != lines.keys() or not all(captions.values()):
        raise ValueError("Missing voice captions")
    actor += "\n" + (mod/"captions.gd").read_text(encoding="utf8").replace(
        "FEMME_CAPTION_BANK", json.dumps(captions, ensure_ascii=False))
    actor = actor.replace('FEMME_PATH', 'OS.get_executable_path().get_base_dir().path_join("frames/")')
    actor = "\nconst FEMME_COUNTS = " + str(counts) + "\n" + actor
    music = (mod/"music.gd").read_text(encoding="utf8")
    music = music.replace("FEMME_MUSIC_DIR", 'OS.get_executable_path().get_base_dir().path_join("music/")')
    # Keep the original embedded pack in place and redirect only the edited entries.
    with game.open("rb") as src:
        src.seek(-12, 2)
        length, magic = struct.unpack("<Q4s",src.read(12))
        start = src.tell()-12-length
        src.seek(start)
        header = src.read(100)
        if magic != b"GDPC" or header[:8] != b"GDPC\x02\0\0\0":
            raise ValueError("Unsupported game build")
        base = struct.unpack_from("<Q",header,24)[0]
        entries = {}
        for _ in range(struct.unpack_from("<I",header,96)[0]):
            name = src.read(int.from_bytes(src.read(4),"little")).rstrip(b"\0").decode()
            entries[name] = src.tell()
            src.seek(36,1)
        def script(name):
            src.seek(entries["res://scripts/"+name+".gd"])
            offset,size = struct.unpack("<QQ",src.read(16))
            src.seek(base+offset)
            return src.read(size).decode()
        dealer = script("DealerIntelligence")
        dealer = patch(dealer,"func BeginDealerTurn():",'femme_idle = 22\n\tfemme_say("dealer_turn")')
        dealer = patch(dealer,"func GrabShotgun():","femme_play(61, 1.1)")
        rounds = patch(script("RoundManager"),"func BeginPlayerTurn():","dealerAI.femme_idle = 14")
        rounds = patch(rounds,"playerCurrentTurnItemArray = []\n\tperm.SetStackInvalidIndicators()",
                       'dealerAI.femme_say("player_turn")')
        rounds = patch(rounds,"func LoadShells():","dealerAI.femme_play(52, 1.1)")
        for key,clip in [("WAIVER",48),("FINAL SHOW1",29),("FINAL SHOW2",49),("FINAL SHOW3",23),("BETTER NOT",24)]:
            line = f'shellLoader.dialogue.ShowText_Forever(tr("{key}"))'
            indent = rounds[:rounds.index(line)].split("\n")[-1]
            rounds = rounds.replace(line, f'dealerAI.femme_play({clip}, 1.8)\n' + indent + line)
        rounds = patch(rounds,"func OutOfHealth(who : String):",'if who == "player": dealerAI.femme_play(64, 3.0)')
        shooting = patch(script("ShotgunShooting"),"func PlayShootingSound():",
                         'roundManager.dealerAI.femme_result(whoshot, shellSpawner.sequenceArray[0] == "live")')
        hands = patch(script("HandManager"),"animator_hands.play(animationName)","dealerAI.femme_item(itemName, true)")
        player = patch(script("ItemInteraction"),"func InteractWith(itemName : String):","dealerIntelligence.femme_item(itemName, false)")
        edits = {"DealerIntelligence":dealer+actor,"RoundManager":rounds,"ShotgunShooting":shooting,
                 "HandManager":hands,"ItemInteraction":player}
        edits["GlobalVariables"] = script("GlobalVariables") + "\nvar femme_pools := {}\nvar femme_recent := []\n" + music
        for name in ["ShellLoader", "ItemManager"]:
            code = []
            for line in script(name).splitlines():
                if line.lstrip().startswith("dialogue.ShowText_"):
                    indent = line[:len(line)-len(line.lstrip())]
                    code.append(indent + 'roundManager.dealerAI.femme_say("dialogue")')
                code.append(line)
            edits[name] = "\n".join(code) + "\n"
        manager = patch(script("MusicManager"),"func LoadTrack():",
                        "var revived = roundManager.playerData.playerEnteringFromDeath and not trackset")
        edits["MusicManager"] = patch(manager, "speaker_music.stream = currentTrack",
            "var song = GlobalVariables.femme_batch_music(currentBatch, revived, roundManager.endless, roundManager.double_or_nothing_rounds_beat)\n"
            "\tspeaker_music.stream = GlobalVariables.femme_music(song, currentTrack)")
        edits["EndlessMode"] = patch(script("EndlessMode"), "roundManager.endless = true",
                                      "roundManager.musicManager.LoadTrack_FadeIn()")
        for manager, speaker, track in [
            ("MenuManager", "speaker_music", "1"),
            ("HeavenManager", "speaker_music", "GlobalVariables.femme_heaven_music()"),
            ("EndingManager", "music_ending", "17 if roundManager.endless else 21"),
        ]:
            play = speaker + ".play()"
            assign = f"{speaker}.stream = GlobalVariables.femme_music({track}, {speaker}.stream)"
            edits[manager] = script(manager).replace(play, assign + "\n\t" + play)
        patch_dialogue(edits, script)
        edits["HealthCounter"] = patch(edits["HealthCounter"], "func _ready():",
            'ui_playername.get_node("../../health UI_dealer side/text_dealer").text = "Фамм"')
        edits["CameraManager"] = patch(script("CameraManager"), "\n\tLerpMovement()", "femme_look(delta)") + "\n" + (mod/"look.gd").read_text(encoding="utf8")
        with tempfile.NamedTemporaryFile(dir=runtime,delete=False) as out:
            tmp = Path(out.name)
            src.seek(0)
            shutil.copyfileobj(src,out,1024*1024)
            out.seek(-12,2)
            for name,code in edits.items():
                blob = code.encode()
                pos = out.tell()
                out.write(blob)
                out.write(bytes(-out.tell()%16))
                end = out.tell()
                out.seek(entries["res://scripts/"+name+".gd"])
                out.write(struct.pack("<QQ",pos-base,len(blob))+hashlib.md5(blob).digest())
                out.seek(end)
            out.write(struct.pack("<Q4s",out.tell()-start,magic))
    shutil.copy2(source/"steam_api64.dll",runtime/"steam_api64.dll")
    tmp.replace(exe)
