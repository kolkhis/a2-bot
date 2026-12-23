import logging
import datetime as dt
import discord
from discord.ext import commands
import sys

log = logging.getLogger("heaven")

BOT_ADMIN_CHANNEL_ID = 1577860449813397586

class Bot(commands.Bot):
    def __init__(self) -> None:
        intents: discord.Intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
        # Tracks (reminder name, date, time) already sent, so a reminder can't fire twice
        self.sent_reminders: set[tuple[str, dt.date, str]] = set()

    async def setup_hook(self) -> None:
        await self.tree.sync()
        log.info("Slash commands synced.")

    async def on_ready(self) -> None:
        log.info(f"Logged in as {self.user} (ID: {self.user.id if self.user else '?'})")
        channel = await self.get_text_channel(BOT_ADMIN_CHANNEL_ID)
        if channel is None:
            sys.stderr.write(f"\x1b[31m[ERROR]:\x1b[0m Bot Admin channel with ID {BOT_ADMIN_CHANNEL_ID} not found. Cannot log member leave.\n")
            return
        await channel.send(f"Bot has come online. Ready to receive commands. Logged in as {self.user} (ID: {self.user.id if self.user else '?'})")

    async def on_member_join(self, member: discord.Member) -> None:
        """Bot event handler, add user stats when they join the guild."""
        print(f"Member {member} has joined the server.")
        channel = await self.get_text_channel(BOT_ADMIN_CHANNEL_ID)
        if channel is None:
            sys.stderr.write(f"\x1b[31m[ERROR]:\x1b[0m Bot Admin channel with ID {BOT_ADMIN_CHANNEL_ID} not found. Cannot log member leave.\n")
            return
        embed = discord.Embed(
            title=f"Member Joined Server",
            description=f"{member.name} has joined the server.",
            color=discord.Color.green(),
        )
        embed.set_thumbnail(url=member.display_avatar.url if member.display_avatar else None)
        embed.add_field(name="Date", value=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inline=False)
        embed.add_field(name="User Details",
                        value=\
                        f"Name: {member.name}\n"\
                        f"Display Name: {member.display_name}\n"\
                        f"Server Nickname: {member.nick}\n"\
                        f"ID: {member.id}\n",
                        inline=False)
        await channel.send(embed=embed)

    async def on_member_remove(self, member: discord.Member) -> None:
        """Bot event handler, remove user stats when they leave the guild."""
        print(f"Member {member} has left the server, removing their stats from the database.")
        channel = await self.get_text_channel(BOT_ADMIN_CHANNEL_ID)
        if channel is None:
            sys.stderr.write(f"\x1b[31m[ERROR]:\x1b[0m Bot Admin channel with ID {BOT_ADMIN_CHANNEL_ID} not found. Cannot log member leave.\n")
            return
        embed = discord.Embed(
            title=f"Member Left Server",
            description=f"{member.name} has left the server.",
            color=discord.Color.red(),
        )
        embed.set_thumbnail(url=member.display_avatar.url if member.display_avatar else None)
        embed.add_field(name="Date", value=dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inline=False)
        embed.add_field(name="User Details",
                        value=\
                        f"Name: {member.name}\n"\
                        f"Display Name: {member.display_name}\n"\
                        f"Server Nickname: {member.nick}\n"\
                        f"ID: {member.id}\n",
                        inline=False)
        await channel.send(embed=embed)

    async def get_text_channel(self, channel_id: int) -> discord.TextChannel | None:
        """Get a channel by ID, first checking the cache, then fetching from the API if not found."""
        c = self.get_channel(channel_id)
        if c is None:
            try:
                c = await self.fetch_channel(channel_id)
            except discord.DiscordException:
                sys.stderr.write(f"\x1b[31m[ERROR]:\x1b[0m Channel with ID {channel_id} not found.\n")
                return None
        return c

