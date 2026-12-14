"""Whisker Quest. Each working agent travels with a cat."""
from yam_theme import scene, sheet, remember, recall, seed

cats = ["mochi", "tiger", "earl", "butter", "hazel", "shadow",
        "sakura", "pumpkin", "pudding", "pepper", "biscuit", "nori"]
places = ["dawn-flowers", "lakeside-town", "mage-library", "autumn-road",
          "snow-north", "meteor-night", "night"]
names = ["Dawn Meadow", "Lakeside", "Mage Library", "Amber Road",
         "Frost Ridge", "Meteor Hill", "Moonlit Camp"]


moves = ["COSMIC MEOW", "TIGER CLAW", "SKY POUNCE", "HOLY PURR",
         "ARROW RAIN", "NINE LIVES", "PETAL FLASH", "CATNIP STORM",
         "HAIRBALL QUAKE", "THUNDERPAW", "ICE WHISKERS", "FISH TIDE"]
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
colors = {"base": "#0b1030", "text": "#f2ecd8", "muted": "#c9c6eb",
          "accent": "#ffd36a", "blue": "#86b4ff", "chrome": "#121a4c",
          "selected": "#3a3f8a", "hover": "#24316b", "border": "#38407e",
          "green": "#7fe0b8", "amber": "#ffd36a"}
ansi = ["#0b1030", "#ff7a6b", "#8fe39b", "#ffd36a", "#86b4ff", "#c49bff",
        "#6fe0c8", "#f2ecd8", "#6e74a8", "#ff9a8a", "#aef0b6", "#ffe39a",
        "#a8caff", "#d8b8ff", "#95f0dc", "#fffaf0"]


def render(state):
    action = state.get("action")
    place = "place-" + state["space"]
    zone = recall(place, state.get("spaceIndex", 0) % 7)
    if action == "travel":
        zone = (zone + 1) % 7
        remember(place, zone)
    camp = recall("camp", False)
    if action == "camp":
        camp = not camp
        remember("camp", camp)
    shade = recall("shade", 0)
    if action == "shade":
        shade = (shade + 1) % 3
        remember("shade", shade)

    # Keep cards for all tabs. Only the visible party can start a battle.
    party = []
    badges = []
    working = []
    rest = []
    for agent in state["agents"]:
        member = seed(agent["id"]) % len(cats)
        job = agent.get("activity", "idle")
        if agent["attention"] and job != "done":
            job = "waiting"
        pose = poses.get(job, [10, 12, 10, "casts a spell"])
        if len(badges) < 12:
            badges.append({"id": agent["id"], "title": cats[member] + " " + pose[3],
                           "icon": sheet(cats[member], 4)})
        if agent.get("tab", state["tab"]) == state["tab"]:
            if job == "idle" or job == "waiting" or job == "done":
                rest.append([member, job, pose])
            else:
                working.append([member, job, pose])
    for group in [working, rest]:
        for actor in group:
            if len(party) < 4:
                party.append(actor)
    if not party:
        for i in range(3):
            party.append([(zone * 3 + i) % 12, "idle", poses["idle"]])

    fighting = len(working) > 0 and not camp
    tick = state.get("turn", 0)
    wave = (tick // 12) % 3
    title = names[zone]
    layers = [sheet(places[zone], tile=True, speed=-3)]
    if fighting:
        enemy = [1, 6, 5, 4, 3, 2, 0][zone]
        enemy = 7 if wave == 2 else (enemy + wave) % 7
        title = title + [" · Wave 1", " · Wave 2", " · Vacuum Golem"][wave]
        monster = [0, 6, 0, 4][tick % 4]
        layers.append(sheet("monsters", enemy * 12 + monster, 2 if monster == 4 else 4,
                            x=-55, anchor=0.73, fps=6, y=5))
        layers.append(sheet("fx", 268 + 10 - tick % 12 * 10 // 11, anchor=0.73, x=-30, y=-25))
    else:
        layers.append(sheet("props", 12, anchor=0.24, x=-31, y=6))
        layers.append(sheet("props", 8 if zone < 5 else 0, 4, x=-26, anchor=0.5, fps=6, y=6))
        if zone >= 5:
            layers.append(sheet("fx", 335, 3, anchor=0.67, x=-45, y=-25, fps=3))

    for i in range(len(party)):
        member = party[i][0]
        job = party[i][1]
        pose = party[i][2]
        anchor = 0.5 + (i - (len(party) - 1) / 2) * 0.095
        if fighting:
            anchor = anchor - 0.08
        else:
            anchor = anchor - 0.08 if i < len(party) / 2 else anchor + 0.08
            if job != "waiting" and job != "done":
                pose = [[22, 6, 4], [60, 4, 5], [64, 4, 5], [0, 4, 3]][i]
                if zone == 1 and i == 0:
                    layers.append(sheet("fx", 344, 4, anchor=anchor, x=12, y=6))
        if job == "done":
            layers.append(sheet("props", 17, 4, anchor=anchor, x=15, y=6))
        # Stagger a full party's combo. Keep the signed frame under YAM's
        # pixel limit even with twelve sidebar portraits and a special.
        if pose[1] == 12 and i != tick % max(1, min(4, len(working))):
            pose = [42, 8, 9]
        if action == "travel" and job != "waiting":
            pose = [36, 6, 8]
        layers.append(sheet(cats[member], pose[0], pose[1], anchor=anchor,
                            x=-125 if pose[0] == 64 else -32, y=6, fps=pose[2]))
        if fighting and i < len(working):
            charge = (tick + i) % 6
            layers.append(sheet("special", 4 + charge, anchor=anchor, x=-14, y=-26))
            if charge == 5:
                title = moves[member]
                layers.append(sheet("special", 13 + member * 2, 2, anchor=0.5, x=-78, y=-20, fps=4))
                layers.append(sheet("special", impacts[member], 3, anchor=0.73, x=-48, y=6, fps=10))
            else:
                effect = effects.get(job, [293, 2])
                impact = job == "delete" or job == "test"
                layers.append(sheet("fx", effect[0], effect[1], anchor=0.73 if impact else anchor,
                                    x=-22 if impact else 18, y=4, fps=10 if impact else 5))

    controls = [{"id": "camp", "title": "Explore" if camp else "Camp"},
                {"id": "travel", "title": "Travel"}]
    # Release 1 hosts can still display the stage without the backdrop API.
    if state.get("spaceIndex") == None:
        return scene(*layers, height=72, scale=1, colors=colors, ansi=ansi, buttons=controls, label=title)
    controls.append({"id": "shade", "title": ["Dim", "Opaque", "Translucent"][shade]})
    return scene(*layers, height=72, scale=1, appearance="dark", colors=colors,
                 wallpaper=sheet("wall-" + places[zone]), opacity=[0.77, 0.9, 1][shade],
                 monospace="Menlo", badges=badges, ansi=ansi, buttons=controls, label=title)
