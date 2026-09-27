"""
Ephemeral /help view: a dropdown that swaps the embed between help sections.
"""
from __future__ import annotations

import discord

from onboarding import HelpSection
from views.stats_view import VIEW_TIMEOUT_SECONDS


class HelpSectionSelect(discord.ui.Select):
    def __init__(self, sections: list[HelpSection]):
        self.sections = {s.key: s for s in sections}
        options = [discord.SelectOption(label=s.label, value=s.key, emoji=s.emoji) for s in sections]
        super().__init__(placeholder="Choose a help section...", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        chosen = self.sections[self.values[0]]
        for option in self.options:
            option.default = option.value == chosen.key
        await interaction.response.edit_message(embed=chosen.embed, view=self.view)


class HelpView(discord.ui.View):
    def __init__(self, sections: list[HelpSection]):
        super().__init__(timeout=VIEW_TIMEOUT_SECONDS)
        self.overview = sections[0].embed
        self.message: discord.Message | None = None
        self.add_item(HelpSectionSelect(sections))

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass
