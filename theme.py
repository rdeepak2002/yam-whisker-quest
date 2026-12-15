"""Whisker Quest. Each agent pane has a cat. Only working cats fight."""
from yam_theme import Sprite, layer, scene, sheet, seed

cats = ["mochi", "tiger", "earl", "butter", "hazel", "shadow",
        "sakura", "pumpkin", "pudding", "pepper", "biscuit", "nori"]
places = ["dawn-flowers", "lakeside-town", "mage-library", "autumn-road",
          "snow-north", "meteor-night", "night"]
titles = ["Dawn Flowers", "Lakeside Town", "Whisker Library", "Autumn Forest Road",
          "Snowy North", "Meteor Shower", "Midnight"]
# Match the chrome and tint to the scenery while keeping the same contrast in both modes.
palettes = [
    ["#1e152e", "#302047", "#633b69", "#ffc586"],
    ["#0b1030", "#121a4c", "#3a3f8a", "#ffd36a"],
    ["#1e1425", "#301d36", "#653e59", "#ffc884"],
    ["#22121f", "#381b2b", "#75343f", "#ffb260"],
    ["#071b2b", "#112e42", "#23546d", "#9ff5ed"],
    ["#140f30", "#251b4a", "#483884", "#fcbfea"],
    ["#0e132b", "#181f3f", "#313c70", "#b8dbff"]]
impacts = [52, 60, 70, 79, 92, 102, 108, 119, 129, 138, 147, 156]
# First frame, frame count, animation rate, sidebar caption.
poses = {"waiting": [50, 2, 3, "needs you"], "done": [52, 8, 7, "found treasure"],
         "idle": [0, 4, 3, "rests"], "read": [22, 6, 5, "reads a grimoire"],
         "search": [6, 4, 5, "tracks footprints"], "write": [28, 8, 7, "writes"],
         "git": [42, 8, 8, "raises the banner"], "test": [10, 12, 14, "strikes"],
         "build": [28, 8, 10, "forges a blade"], "install": [60, 4, 6, "refuels"],
         "delete": [42, 8, 7, "calls meteors"], "web": [36, 6, 7, "flies"]}
effects = {"build": [301, 3], "git": [306, 2], "install": [311, 2],
           "search": [318, 1], "delete": [313, 2], "read": [333, 2],
           "test": [315, 3], "web": [342, 2], "write": [284, 3]}


def render(state):
    zone = state.get("spaceSlot", state.get("spaceIndex", 0)) % len(places)
    palette = palettes[zone]
    colors = {"base": palette[0], "text": "#f2ecd8", "muted": "#c9c6eb",
              "accent": palette[3], "blue": "#a5ccff", "chrome": palette[1],
              "selected": palette[2], "hover": palette[2], "border": palette[2],
              "green": "#7fe0b8", "amber": "#ffd36a"}
    ansi = [palette[0], "#ff7a6b", "#8fe39b", "#ffd36a", "#86b4ff", "#c49bff",
            "#6fe0c8", "#f2ecd8", "#929ac9", "#ff9a8a", "#aef0b6", "#ffe39a",
            "#a8caff", "#d8b8ff", "#95f0dc", "#fffaf0"]

    appearance = "dark"
    opacity = 0.77
    if not state.get("dark", True):
        appearance = "light"
        opacity = 0.93
        tint = [
            ["#fff9f3", "#f9e7db", "#f4cebd", "#893659"],
            ["#f4fbff", "#e1f1fb", "#beddff", "#294c91"],
            ["#fff9eb", "#faebce", "#ead4ac", "#813558"],
            ["#fff8ed", "#fce5d6", "#ffd0ab", "#932d20"],
            ["#f3ffff", "#def5f5", "#bde6ed", "#135778"],
            ["#fbf8ff", "#eee6fa", "#d9cbfa", "#613394"],
            ["#f7f8ff", "#e6eaff", "#cfdafe", "#383a82"]][zone]
        colors = {"base": tint[0], "text": "#251937", "muted": "#554560",
                  "accent": tint[3], "blue": "#154691", "chrome": tint[1],
                  "selected": tint[2], "hover": tint[2], "border": "#a896b2",
                  "green": "#116047", "amber": "#83420b"}
        ansi = ["#251937", "#982c35", "#205d38", "#85400a", "#244da1", "#783574",
                "#145e69", "#e7dbf0", "#605171", "#b12e31", "#186a45", "#925014",
                "#314eb0", "#863780", "#186379", tint[0]]

    # Keep cards for all tabs. Only the visible party can start a battle.
    party = []
    badges = []
    working = []
    rest = []
    complete = False
    modern = state.get("spaces") != None
    if modern:
        zones = []
        for space in state["spaces"]:
            if len(zones) < 64:
                place = space["slot"] % len(places)
                zones.append({"id": space["id"], "title": titles[place],
                              "icon": sheet("zone-" + places[place])})
        for agent in state.get("sidebarAgents", state["agents"]):
            if len(badges) < 24:
                cat = cats[seed(agent["id"]) % len(cats)]
                task = agent.get("activity", "idle")
                if agent["attention"] and task != "done":
                    task = "waiting"
                face = poses.get(task, [6, 4, 6, "is thinking"])
                badges.append({"id": agent["id"], "title": cat + " " + face[3],
                               "icon": sheet("avatar-" + cat, face[0], min(6, face[1]), fps=min(8, face[2]))})
    # The host plans the entire fight from the original Herdr timeline.
    # Keep the compact stage below for hosts without that renderer.
    if modern and state.get("questStage", False):
        return scene(sheet(places[zone], tile=True), height=72, scale=1, placement="panels",
                     appearance=appearance, colors=colors, wallpaper=sheet("wall-" + places[zone]),
                     opacity=opacity, font="Galmuri9", monospace="Menlo", badges=badges,
                     space_badges=zones, ansi=ansi)
    for agent in state["agents"]:
        member = seed(agent["id"]) % len(cats)
        job = agent.get("activity", "idle")
        if agent["attention"] and job != "done":
            job = "waiting"
        pose = poses.get(job, [10, 12, 10, "casts a spell"])
        if not modern and len(badges) < 12:
            badges.append({"id": agent["id"], "title": cats[member] + " " + pose[3],
                           "icon": sheet("face-" + cats[member])})
        if agent.get("tab", state["tab"]) == state["tab"]:
            if job == "idle" or job == "waiting" or job == "done":
                rest.append([member, job, pose])
                if job == "done":
                    complete = True
            else:
                working.append([member, job, pose])
    for group in [working, rest]:
        for actor in group:
            if len(party) < 4:
                party.append(actor)
    fighting = len(working) > 0
    tick = state.get("turn", 0) % 38
    victory = (complete and not fighting) or (fighting and tick >= 36)
    fighting = fighting and not victory
    wave = (tick // 12) % 3
    left = 0.07 if modern else 0.5
    right = 0.88 if modern else 0.5
    enemy_x = -53 if modern else 163
    layers = [sheet(places[zone], tile=True)]
    if fighting:
        enemy = [1, 6, 5, 4, 3, 2, 0][zone]
        enemy = 7 if wave == 2 else (enemy + wave) % 7
        monster = [0, 6, 0, 4][tick % 4]
        layers.append(sheet("monsters", enemy * 12 + monster, 2 if monster == 4 else 4,
                            x=enemy_x, anchor=right, fps=6, y=6))
        layers.append(sheet("fx", 268 + 10 - tick % 12 * 10 // 11, anchor=right, x=enemy_x+21, y=0))
    elif victory:
        layers.append(sheet("victory", 0, 8, anchor=0.5, x=-50, y=3, fps=8, bob=2, period=1.6))
        layers.append(sheet("treasure", 0, 4, anchor=0.5, x=-21, y=27, fps=6))
    else:
        layers.append(sheet("props", 12, anchor=0.24, x=-31, y=6))
        layers.append(sheet("props", 8 if zone < 5 else 0, 4, x=-26, anchor=0.5, fps=6, y=6))
        if zone >= 5:
            layers.append(sheet("fx", 335, 3, anchor=0.67, x=-45, y=-25, fps=3))

    for i in range(len(party)):
        member = party[i][0]
        job = party[i][1]
        pose = party[i][2]
        # The two edges stay independent as the sidebar changes width.
        x = (i * 2 - len(party) + 1) * 46
        if fighting:
            x = 12 + i * 74 if modern else x - 90
        else:
            x = (12 + i * 74) if modern else x - 112 if i < len(party) / 2 else x + 112
            if victory and job != "waiting":
                pose = poses["done"]
            elif job != "waiting" and job != "done":
                pose = [[22, 6, 4], [60, 4, 5], [64, 4, 5], [0, 4, 3]][i]
                if zone == 1 and i == 0:
                    layers.append(sheet("fx", 344, 4, anchor=left, x=x+12, y=6))
        # Stagger big combos so the other cats can settle into a guard.
        attacker = tick % max(1, min(4, len(working)))
        if pose[1] >= 10 and i != attacker:
            pose = [42, 6, 9]
        offset = 125 if pose[0] == 64 else 32
        layers.append(sheet(cats[member], pose[0], pose[1], anchor=left,
                            x=x-offset, y=6, fps=pose[2]))
        if fighting and i < len(working):
            charge = (tick + i) % 6
            layers.append(sheet("special", 4 + charge, anchor=left, x=x-14, y=1))
            if charge == 5:
                layers.append(sheet("special", 13 + member * 2, 2, anchor=left, x=x+13, y=1, fps=4))
                layers.append(sheet("special", impacts[member], 3, anchor=right, x=enemy_x+3, y=6, fps=10))
            else:
                effect = effects.get(job, [293, 2])
                impact = job == "delete" or job == "test"
                layers.append(sheet("fx", effect[0], effect[1], anchor=right if impact else left,
                                    x=enemy_x+29 if impact else x+18, y=4, fps=10 if impact else 5))
    if fighting:
        # A hit, a projectile, then a counter. Every sixth beat is a special.
        count = min(4, len(working))
        special = tick % 6 >= 6 - count
        counter = tick % 3 == 2 and not special
        if special:
            caster = 5 - tick % 6
            shooter = (caster * 2 - len(party) + 1) * 46 - 90
            element = party[caster][0]
        else:
            shooter = (attacker * 2 - len(party) + 1) * 46 - 90
            element = party[attacker][0]
        if modern:
            shooter = 12 + (caster if special else attacker) * 74
        if counter:
            layers.append(sheet("fx", 180, 4, anchor=left, x=shooter-22, y=-4, fps=5))
        elif tick % 3 == 0 and not special:
            layers.append(sheet("fx", 196, 4, anchor=right, x=enemy_x+86, y=2, fps=5))
        else:
            layers.append(sheet("fx", 184, 4, anchor=right, x=enemy_x+86, y=2, fps=6))
        if counter or special or tick % 3 == 1:
            tint = ["#85ecff", "#ffb56e", "#ccadff", "#ffe881", "#89ffc2", "#f68aff"]
            glow = "#ff755c" if counter else tint[element % 6]
            length = 384 if modern else 183 - shooter
            frames = []
            for f in range(6):
                bolt = Sprite(length, 16)
                tip = (f + 1) * length // 6
                tail = max(0, tip - 48)
                if special:
                    tip = min(length, tip * 2)
                    tail = max(0, (f - 3) * length // 3)
                a = length - tip if counter else tail
                span = tip - tail
                radius = 5 if special else 3
                bolt.rect(a, 8-radius, span, radius*2, glow)
                bolt.rect(a, 7, span, 2, "#fff8dd")
                bolt.rect(a+span//2, 0, 2, 16, glow)
                bolt.rect(a+span//2-4, 6, 10, 4, "#ffffff")
                frames.append(bolt)
            if modern:
                layers.append(layer(*frames, x=shooter+25, anchor=left, y=34, fps=8,
                                    end_anchor=right, end_x=enemy_x+45))
            else:
                layers.append(layer(*frames, x=shooter+25, anchor=0.5, y=34, fps=8))

    if modern:
        return scene(*layers, height=72, scale=1, placement="panels", appearance=appearance,
                     colors=colors, wallpaper=sheet("wall-" + places[zone]), opacity=opacity,
                     font="Galmuri9", monospace="Menlo", badges=badges, space_badges=zones, ansi=ansi)
    # Older YAM releases only support a stage.
    if state.get("spaceIndex") == None:
        return scene(*layers, height=72, scale=1, colors=colors, ansi=ansi)
    return scene(*layers, height=72, scale=1, appearance=appearance, colors=colors,
                 wallpaper=sheet("wall-" + places[zone]), opacity=opacity,
                 monospace="Menlo", badges=badges, ansi=ansi)
