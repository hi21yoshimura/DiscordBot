import discord
from discord.ext import commands
from atproto import Client # type: ignore
import json
import pretty_help
from pretty_help import PrettyHelp
import datetime

from discord import app_commands
from cogs.notification import RatingView
intents = discord.Intents.default()

initial_extensions = (
    "cogs.command",
    "cogs.notification",
)

description = '''こんにちは！'''

# チャンネル指定
Manage_Channel = 1062947540493942794

# ずんだもん
zunda = 'https://i.imgur.com/6bgRNLR.png'

# helpコマンドのembedの下の文字
ending_note = "Pasted from Satt \nFor help: {help.clean_prefix}{help.invoked_with}"

class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(command_prefix='!', #コマンドの前に付く記号を指定
                         description=description, # 概要欄
                         intents=intents,
                         help_command=PrettyHelp(menu=pretty_help.AppMenu(),
                                                 index_title="助けが必要ですか？", # embedのタイトル
                                                 color= 0x191919, # 色
                                                 ending_note=ending_note, # フッター
                                                 thumbnail_url=zunda, # サムネイル
                                                 send_typing=False,
                                                 sort_commands=True
                                                 )
                        )
    
    async def setup_hook(self) -> None: # ログインする前に実行されるイベント
        # 永続Viewを登録する
        self.add_view(RatingView())
        print("永続View(RatingView)を登録しました。")

        await bot.load_extension("jishaku") # jishakuをロードする
        for extension in initial_extensions: #cogをロードする
            try:
                await self.load_extension(extension)
            except Exception as e:
                print(e)
                print(f"Failed to load extension {extension}.")

    async def on_ready(self): # 起動時に実行されるイベント
        print(f'{self.user.name}#{self.user.discriminator} ({self.user.id})としてログインしました！')

        # ここでスラッシュコマンドを登録（Sync）します
        try:
            synced = await self.tree.sync()
            print(f"{len(synced)}個のコマンドを同期しました")
        except Exception as e:
            print(e)

        '''
        通知機能をnotification.pyで管理するため以下2行は削除
        channel = bot.get_channel(Manage_Channel)
        await channel.send(f'botが起動しました！ @{datetime.datetime.now().strftime("%H:%M:%S")}')
        '''

bot = MyBot()
# tokenをロード
bot_token = ''
with open("data/!important/bot_token.json", "r", encoding="utf-8") as f:
    bot_token = json.load(f)

bot.run(bot_token)
