import os, discord, datetime, chat_exporter, io
from discord.ext import commands
from discord.ui import View, Button

# --- إعداداتك الثابتة (IDs) ---
LOG_CHANNEL_ID = 1454262285710266552
ADMIN_ROLE_ID = 1454194044853817465
ALLOWED_ROLE_ID = 1453728276693385435 # الرتبة المسموح لها تستخدم الـ Setup
TICKET_IMAGE = "https://i.postimg.cc/MKFQZCBd/Screenshot-20260226-003201-Discord.jpg" 
# ----------------------

intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents)

class CloseView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="إغلاق التكت 🔒", style=discord.ButtonStyle.danger, custom_id="close_final")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        log_channel = bot.get_channel(LOG_CHANNEL_ID)
        
        transcript = await chat_exporter.export(interaction.channel)
        if transcript is not None:
            file = discord.File(io.BytesIO(transcript.encode()), filename=f"ticket-{interaction.channel.name}.html")
            if log_channel:
                embed_log = discord.Embed(title="📂 سجل إغلاق تكت", description=f"**اسم التكت:** `{interaction.channel.name}`\n**بواسطة:** {interaction.user.mention}", color=0x9b59b6)
                await log_channel.send(embed=embed_log, file=file)
        
        await interaction.followup.send("✅ تم حفظ اللوق بنجاح، سيتم الحذف...")
        await interaction.channel.delete()

class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="فتح تذكرة 🎫", style=discord.ButtonStyle.success, custom_id="open_final")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        user = interaction.user
        
        channel = await guild.create_text_channel(name=f"🎫-{user.name}")
        role = guild.get_role(ADMIN_ROLE_ID)
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True, manage_channels=True)
        }
        if role:
            overwrites[role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
            
        await channel.edit(overwrites=overwrites)
        await interaction.response.send_message(f"✅ تم فتح تذكرتك: {channel.mention}", ephemeral=True)
        
        mention_str = f"{user.mention} | <@&{ADMIN_ROLE_ID}>"
        embed_welcome = discord.Embed(
            title="🎯 تذكرة جديدة",
            description=f"مرحباً {user.mention}، سيتم الرد عليك من قبل <@&{ADMIN_ROLE_ID}> قريباً.",
            color=0x9b59b6
        )
        embed_welcome.set_image(url=TICKET_IMAGE)
        await channel.send(content=mention_str, embed=embed_welcome, view=CloseView())

@bot.event
async def on_ready():
    bot.add_view(TicketView())
    bot.add_view(CloseView())
    chat_exporter.init_exporter(bot)
    print(f"✅ {bot.user.name} جاهز للعمل!")

@bot.command()
@commands.has_role(ALLOWED_ROLE_ID) # هنا القفل، فقط الرتبة المحددة تستخدمه
async def setup(ctx):
    await ctx.message.delete() # يمسح كلمة !setup عشان الترتيب
    embed_setup = discord.Embed(
        title="✨ مركز الدعم والمساعدة",
        description=(
            "نحن هنا لخدمتك إذا واجهت أي مشكلة أو كان لديك استفسار، "
            "اضغط على الزر بالأسفل لفتح تذكرة تواصل مباشرة.\n\n"
            "**نظام التكت التلقائي | NK BOT**"
        ),
        color=0x9b59b6
    )
    embed_setup.set_image(url=TICKET_IMAGE)
    await ctx.send(embed=embed_setup, view=TicketView())

# رسالة خطأ لو شخص ما معه الرتبة حاول يستخدم الأمر
@setup.error
async def setup_error(ctx, error):
    if isinstance(error, commands.MissingRole):
        await ctx.send("❌ عذراً، هذا الأمر مخصص لأصحاب الرتب العليا فقط!", delete_after=5)

bot.run(os.environ['DISCORD_TOKEN'])
