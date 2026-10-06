"""
/iroh: a fortune-telling panel that answers questions with Uncle Iroh's wisdom and tea.
"""
from __future__ import annotations

import random
from pathlib import Path

import discord

from utils.gifs import attach_gif

GIF_DIR = Path(__file__).parent.parent / "assets" / "images" / "iroh" # optional local GIFs
GIF_URLS: dict[str, list[str]] = {
    "yes": [
        "https://tenor.com/view/iroh-white-lotus-gif-9579324838518627132",
        "https://tenor.com/view/smile-iroh-avatar-the-last-airbender-happy-delighted-gif-1765642416692410283",
    ],
    "maybe": [
        "https://tenor.com/view/hmmm-iroh-avatar-the-last-airbender-thinking-avatar-the-last-airbender-gif-3400931073501085944",
        "https://tenor.com/view/uncle-iroh-flow-avatar-uncle-iroh-iroh-flow-gif-17310650",
    ],
    "no": [
        "https://tenor.com/view/iroh-disappoint-gif-23348845",
        "https://i.pinimg.com/originals/78/1c/95/781c95e6c5a3df2ec5a8cc2a6f9dae69.gif",
    ],
    # Used instead of the mood's GIFs by answers tagged "tea" below; falls back to the mood's if empty.
    "tea": [
        "https://tenor.com/view/avatar-the-last-airbender-iroh-uncle-iroh-tea-ba-sing-se-gif-20429743",
    ],
}

# (answer, mood[, gif pool]) — the mood picks the embed colour and, unless a pool is given, the GIFs.
ANSWERS: list[tuple[str, str] | tuple[str, str, str]] = [
    ("Yes. Sometimes life needs fewer questions and more tea.", "yes"),
    ("Without a doubt. Even the Fire Nation falls to the right moment.", "yes"),
    ("Yes, and you already knew it in your heart.", "yes"),
    ("The signs point to yes. Pour yourself a cup to celebrate.", "yes"),
    ("It is likely. Good things come to those who steep patiently.", "yes"),
    ("Destiny is a funny thing. I would say yes.", "yes"),
    ("Hmm, the leaves are cloudy. Ask me again after a cup of jasmine tea.", "maybe", "tea"),
    ("Perhaps. Sometimes the answer is hidden in the question itself.", "maybe"),
    ("Only you can decide. I will be here with tea either way.", "maybe", "tea"),
    ("Not yet clear. Even the Spirit World needs time to think.", "maybe"),
    ("Sharing tea with a fascinating stranger is one of life's true delights. But the answer? Unclear.", "maybe", "tea"),
    ("Pride is not the opposite of shame, but its source. Ask yourself why you ask.", "maybe"),
    ("I would not count on it, my friend.", "no"),
    ("No. But do not despair, there is always another path.", "no"),
    ("My sources say no. Perhaps your tea is too weak.", "no"),
    ("Sadly, no. Even a dragon of the west cannot fly without wings.", "no"),
    ("Do not rush in. The answer is no, for now.", "no"),
    ("Failure is only the opportunity to begin again, this time more wisely. So — no.", "no"),
]

COLORS = {"yes": discord.Color.green(), "maybe": discord.Color.gold(), "no": discord.Color.red()}


async def build_iroh_reply(question: str) -> tuple[discord.Embed, discord.File | None, str | None]:
    """(embed, file to attach, text to send alongside). Page links like tenor.com/view/... are resolved to the direct
    GIF; if that fails the link is returned as text.
    """
    answer, mood, *pool = random.choice(ANSWERS)
    pool = pool[0] if pool else mood
    embed = discord.Embed(
        title="🍵 Uncle Iroh says...",
        description=f"**You asked**\n{question[:1000]}\n\n**Iroh's answer**\n{answer}",
        color=COLORS[mood],
    )
    if not GIF_URLS.get(pool) and not any((GIF_DIR / pool).glob("*")):
        pool = mood  # nothing configured for this pool yet
    file, content = await attach_gif(embed, GIF_DIR / pool, GIF_URLS.get(pool, []), "iroh")
    return embed, file, content
