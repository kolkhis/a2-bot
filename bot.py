import logging
import datetime as dt
import discord
from discord.ext import commands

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

    async def on_member_remove(self, member: discord.Member) -> None:
        """Bot event handler, remove user stats when they leave the guild."""
        print(f"Member {member} has left the server, removing their stats from the database.")
        channel = self.get_channel(BOT_ADMIN_CHANNEL_ID)
        if channel is None:
            try:
                channel = await self.fetch_channel(BOT_ADMIN_CHANNEL_ID)
            except discord.DiscordException:
                sys.stderr.write(f"\x1b[31m[ERROR]:\x1b[0m Bot Admin channel with ID {BOT_ADMIN_CHANNEL_ID} not found. Cannot log member removal.\n")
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
        embed.add_field(name="Action", value="Removing their stats from the database.", inline=False)
        await channel.send(embed=embed)

        # cursor = self.db.cursor()
        # cursor.execute(
        #     """
        #     DELETE FROM users
        #     WHERE user_id = ?
        #     """,
        #     (member.id,)
        # )
        # self.db.commit()

