"""
Short "which bender are you?" quiz view. One message is edited question by question;
each answer scores a point for one bending style and the most-picked one wins (ties are broken at random).
"""
from __future__ import annotations

import random
from collections import Counter
from pathlib import Path

import discord

from utils.gifs import attach_gif

GIF_DIR = Path(__file__).parent.parent / "assets" / "images" / "bender"  # optional local GIFs: water/ earth/ fire/ air/ avatar/
# Page links or direct .gif URLs shown with the result, one list per element (add yours here).
GIF_URLS: dict[str, list[str]] = {
    "water": [
        "https://tenor.com/view/katara-avatar-the-last-airbender-atla-anime-water-bender-gif-1541017790245454453",
        "https://tenor.com/view/desna-eska-korra-the-legend-of-korra-avatar-gif-23957092",
        "https://tenor.com/view/water-bending-avatar-gif-9239728",
        "https://tenor.com/view/legend-of-korra-gif-27596037",
    ],
    "earth": [
        "https://tenor.com/view/adult-toph-toph-adult-adult-toph-beifong-the-best-earthbender-in-the-world-greatest-earthbender-gif-12211044266732912104",
        "https://tenor.com/view/toph-earthbending-earth-avatar-the-gif-27618729",
        "https://tenor.com/view/bolin-earthbending-earthbend-legend-of-korra-book-4-gif-11304438335946934987",
        "https://tenor.com/view/suyin-suyin-beifong-earthbend-earthbending-legend-of-korra-gif-6238397176157722411",
    ],
    "fire": [
        "https://tenor.com/view/avatar-avatar-the-last-airbender-agni-kai-the-last-agni-kai-zuko-gif-25749243",
        "https://tenor.com/view/avatar-avatar-the-last-air-bender-azula-firebending-agni-kai-gif-17852903",
        "https://tenor.com/view/mako-lok-gif-20455925",
        "https://tenor.com/view/advanced-pyrokinesis-destruction-ozai-avatar-gif-13676465",

    ],
    "air": [
        "https://tenor.com/view/avatar-the-last-airbender-aang-animation-anime-gif-18085807",
        "https://tenor.com/view/avatar-tenzin-airbender-monk-airbending-gif-5692261",
        "https://i.pinimg.com/originals/6c/2b/8c/6c2b8c7697a1284b711567ddf3cb6b7f.gif",
        "https://tenor.com/view/avatar-the-last-airbender-avatar-girl-korra-zaheer-fight-gif-15454371252046384658"
    ],
    # Shown when three or more elements tie for first.
    "avatar": [
        "https://tenor.com/view/about-to-attack-aang-avatar-aang-the-last-airbender-airbending-air-attack-gif-384658465664660865",
        "https://tenor.com/view/avatar-elements-gif-25165374",
        "https://i.redd.it/ho230tbe5p7c1.gif",
    ],
}

ELEMENTS: dict[str, dict] = {
    "water": {
        "emoji": "💧", "name": "Waterbender", "color": discord.Color.blue(),
        "blurb": "Adaptable and caring. Like the tides, you know when to flow, when to push and when to heal. "
                 "Your alliance mates lean on your calm and your willingness to listen.",
    },
    "earth": {
        "emoji": "🪨", "name": "Earthbender", "color": discord.Color.dark_green(),
        "blurb": "Steady and patient. You hold the line, build things properly and don't move until you're sure. "
                 "Every alliance needs someone who can't be shaken.",
    },
    "fire": {
        "emoji": "🔥", "name": "Firebender", "color": discord.Color.red(),
        "blurb": "Driven and bold. You bring the energy, the ambition and the first charge into every invasion. "
                 "Just remember: fire needs breath, not only fury.",
    },
    "air": {
        "emoji": "💨", "name": "Airbender", "color": discord.Color.from_rgb(240, 200, 90),
        "blurb": "Free-spirited and clever. You find the way around the problem and keep morale light when things get heavy. "
                 "Nobody in the alliance is quite as hard to pin down.",
    },
}

# Three or more elements tied for first means you've mastered several: the Avatar.
AVATAR = {
    "emoji": "🌏", "name": "Avatar", "color": discord.Color.purple(),
    "blurb": "Your answers refuse to pick one path. You carry the calm of water, the resolve of earth, the fire to act "
             "and the freedom of air. Only the Avatar masters more than one element.",
}

# Each question: (prompt, {element: option text}).
QUESTIONS: list[tuple[str, dict[str, str]]] = [
    ("A free afternoon appears. What do you do?", {
        "air": "Wander somewhere new with no plan.",
        "earth": "Tend to something I've been building, slowly and properly.",
        "fire": "Chase a challenge, a race or a hard training session.",
        "water": "Be there for a friend who needs me.",
    }),
    ("Your alliance is losing an invasion. You...", {
        "fire": "Charge in harder.",
        "earth": "Hold the line and wait for the opening.",
        "water": "Adapt the plan and redirect the pressure.",
        "air": "Find a clever way around the fight.",
    }),
    ("Which quality do you value most?", {
        "fire": "Passion",
        "earth": "Stability",
        "water": "Compassion",
        "air": "Freedom",
    }),
    ("Uncle Iroh offers you a cup of tea. Which one?", {
        "fire": "Spicy ginger, served scalding.",
        "earth": "Rich roasted oolong.",
        "water": "Soothing chamomile.",
        "air": "Light, floral jasmine.",
    }),
    ("Someone disagrees with you in alliance chat.", {
        "fire": "I speak up, firmly.",
        "earth": "I stand my ground, calmly.",
        "water": "I listen and look for common ground.",
        "air": "I laugh it off and change the subject.",
    }),
    ("A new member joins your alliance and feels lost. You...", {
        "fire": "Fire them up with a first goal to chase.",
        "earth": "Show them the ropes patiently, step by step.",
        "water": "Check in on how they're feeling.",
        "air": "Make them laugh and make it feel easy.",
    }),
    ("The alliance gets a big reward. How do you use it?", {
        "fire": "Go all in on the strongest attack.",
        "earth": "Save it and build something that lasts.",
        "water": "Share it so everyone benefits.",
        "air": "Try something unexpected nobody planned for.",
    }),
    ("Pick a place to rest.", {
        "fire": "A volcano rim at sunrise.",
        "earth": "A quiet garden behind high walls.",
        "water": "A moonlit shore.",
        "air": "A temple above the clouds.",
    }),
]

NUMBERS = ("1️⃣", "2️⃣", "3️⃣", "4️⃣")


async def build_result_embed(scores: Counter, user: discord.abc.User) -> tuple[discord.Embed, discord.File | None, str | None]:
    """(embed, file to attach, link to post below if the GIF page link couldn't be resolved)."""
    top = max(scores.values(), default=0)
    tied = [e for e in ELEMENTS if scores[e] == top]
    if len(tied) >= 3:
        winner, info = "avatar", dict(AVATAR)
        info["blurb"] += " You tied: " + ", ".join(ELEMENTS[e]["name"] for e in tied) + "."
    else:
        winner = random.choice(tied)
        info = ELEMENTS[winner]
    embed = discord.Embed(
        title=f"{info['emoji']} {user.display_name}, you are {'an' if info['name'][0] in 'AEIOU' else 'a'} {info['name']}!",
        description=info["blurb"],
        color=info["color"],
    )
    embed.add_field(
        name="Your answers",
        value="\n".join(
            f"{ELEMENTS[e]['emoji']} {ELEMENTS[e]['name']}: {'▰' * scores[e]}{'▱' * (len(QUESTIONS) - scores[e])}"
            for e in ELEMENTS
        ),
        inline=False,
    )
    file, content = await attach_gif(embed, GIF_DIR / winner, GIF_URLS.get(winner, []), "bender")
    return embed, file, content


class BenderQuizView(discord.ui.View):
    def __init__(self, user: discord.abc.User):
        super().__init__(timeout=180)
        self.user = user
        self.scores: Counter = Counter()
        self.step = 0
        self.message: discord.Message | None = None
        self._options: list[tuple[str, str]] = []
        self._load_question()

    def _load_question(self) -> None:
        """Shuffle this question's options and rebuild the 1-4 buttons to match."""
        self._options = list(QUESTIONS[self.step][1].items())
        random.shuffle(self._options)
        self.clear_items()
        for i, (element, _) in enumerate(self._options):
            button = discord.ui.Button(label=str(i + 1), style=discord.ButtonStyle.secondary)
            button.callback = self._make_callback(element)
            self.add_item(button)

    def _make_callback(self, element: str):
        async def callback(interaction: discord.Interaction):
            self.scores[element] += 1
            self.step += 1
            if self.step < len(QUESTIONS):
                self._load_question()
                await interaction.response.edit_message(embed=self.question_embed(), view=self)
            else:
                self.stop()
                # Answer Discord first: looking up a Tenor link can take longer than the 3 s interaction deadline.
                await interaction.response.defer()
                embed, file, content = await build_result_embed(self.scores, self.user)
                await interaction.edit_original_response(embed=embed, view=None, attachments=[file] if file else [])
                if content:
                    await interaction.followup.send(content)  # message text sits above embeds, so the link gets its own message
        return callback

    def question_embed(self) -> discord.Embed:
        prompt, _ = QUESTIONS[self.step]
        embed = discord.Embed(
            title=f"🌀 Which bender are you? ({self.step + 1}/{len(QUESTIONS)})",
            description=f"**{prompt}**\n\n" + "\n".join(f"{NUMBERS[i]} {text}" for i, (_, text) in enumerate(self._options)),
            color=discord.Color.gold(),
        )
        embed.set_footer(text=f"{self.user.display_name}'s quiz. Pick a number below.")
        return embed

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.user.id:
            await interaction.response.send_message("This quiz belongs to someone else. Run `/benderquiz` for your own!", ephemeral=True)
            return False
        return True

    async def on_timeout(self) -> None:
        if self.message is not None:
            try:
                await self.message.edit(content="⌛ The quiz timed out. Run `/benderquiz` to try again.", embed=None, view=None)
            except discord.HTTPException:
                pass
