"""Whisker Quest. Each working agent travels with a cat."""
from yam_theme import scene, sheet, remember, recall, seed

cats = ["mochi", "tiger", "earl", "butter", "hazel", "shadow",
        "sakura", "pumpkin", "pudding", "pepper", "biscuit", "nori"]
places = ["dawn-flowers", "lakeside-town", "mage-library", "autumn-road",
          "snow-north", "meteor-night", "night"]
names = ["Dawn Meadow", "Lakeside", "Mage Library", "Amber Road",
         "Frost Ridge", "Meteor Hill", "Moonlit Camp"]


def render(state):
    action = state.get("action")
    home = seed(state["space"])
    zone = (home + recall("distance", 0)) % len(places)
    camp = recall("camp", False)
    if action == "travel":
        zone = (zone + 1) % len(places)
        remember("distance", (zone - home) % len(places))
    if action == "camp":
        camp = not camp
        remember("camp", camp)

    agents = state["agents"]
    size = len(agents)
    layers = [sheet(places[zone], tile=True, speed=-3)]
    if camp:
        layers.append(sheet("props", 12, 1, x=-44, anchor=0.20, y=6))
        layers.append(sheet("props", 0, 4, x=-24, anchor=0.5, fps=8, y=6))
        layers.append(sheet("props", 17, 4, x=-26, anchor=0.78, fps=4, y=6))
    else:
        enemy = (seed(state["tab"]) + zone) % 8
        layers.append(sheet("monsters", enemy * 12, 4, x=-55, anchor=0.71, fps=5, y=5))

    # An idle party sleeps, reads or has a snack. A new request wakes its cat.
    count = min(5, size) if size else 3
    for index in range(count):
        start = [0, 22, 64][index % 3]
        frames = 6 if start == 22 else 4
        rate = 4
        member = seed(state["space"]) + index
        if size:
            agent = agents[index]
            member = seed(agent["id"])
            if agent["attention"]:
                start = 50
                frames = 2
                rate = 3
            elif not camp:
                start = 10 if index == count - 1 else 28
                frames = 12 if start == 10 else 8
                rate = 10 if start == 10 else 7
        if not size and not camp:
            start = 36 if action == "travel" else 22 if index == 1 else 4
            frames = 2 if start == 4 else 6
            rate = 7 if start == 36 else 3
        if action == "travel" and size and not agent["attention"]:
            start = 36
            frames = 6
            rate = 7
        anchor = 0.5 + (index - (count - 1) / 2) * 0.095
        if camp:
            anchor = anchor - 0.088 if index < count / 2 else anchor + 0.088
        else:
            anchor = anchor - 0.08
        layers.append(sheet(cats[member % len(cats)], start, frames, anchor=anchor, x=-125 if start == 64 else -32, y=6, fps=rate))

    colors = {"blue": "#8b4cb1", "accent": "#763592", "chrome": "#faf5fc",
              "hover": "#f0e6f7", "selected": "#ead8fa", "border": "#e1d6ea"}
    if state["dark"]:
        colors = {"base": "#1c1929", "blue": "#c597fb", "accent": "#cbaaff",
                  "chrome": "#272238", "hover": "#352e48", "selected": "#46365e",
                  "border": "#423852"}
    return scene(*layers, height=72, scale=1, colors=colors,
                 buttons=[{"id": "camp", "title": "Explore" if camp else "Camp"},
                          {"id": "travel", "title": "Travel"}],
                 label="Whisker Quest · " + names[zone])
