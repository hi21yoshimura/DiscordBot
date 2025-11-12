import discord
from discord.ext import commands
import random
from atproto import Client # type: ignore
import asyncio
import json
#from cogs.diyembed import diyembed

from discord import app_commands
intents = discord.Intents.default()
import sqlite3

db_name = 'user_data.db'


# 磨かれるもののリスト
items = [
    "歯", "靴", "金属（例えば、銀）", "宝石", "車のボディ", "鏡", "メガネ", "木材", 
    "陶器", "ステンレス", "ガラス", "メタルフィギュア", "時計", "銅製品", "銀器", 
    "磁器", "照明器具", "スチール", "アルミニウム", "レザー製品", "チタン", "金", 
    "ステンレス製のカトラリー", "アクセサリー", "タイル", "プラスチック", "銅線", 
    "シルバーアクセサリー", "ノートパソコンの表面", "スマートフォン", "カメラレンズ", 
    "音楽機器", "彫刻", "家具", "イヤリング", "ブレスレット", "リング", "ペンダント", 
    "スポーツ用具", "自転車のフレーム", "ヘルメット", "メダル", "ビンの口", 
    "磨き仕上げされた石", "アート作品", "眼鏡のフレーム", "すり鉢", "すりこぎ", 
    "鋼材", "磨かれた大理石", "自動車部品", "ドアノブ", "銀のカップ", "風鈴", 
    "酒器", "スポーツカップ", "ペンケース", "織物の装飾", "磨き上げられたトロフィー", 
    "工具", "アンティーク家具", "鉄製品", "電子機器の筐体", "金属製の装飾品", "ホイール", 
    "キッチン用品", "スポーツウェア（光沢加工されたもの）", "襟章", "高級筆記具", 
    "研磨剤で磨かれた木彫り", "革製のベルト", "ステンレス製の調理器具", "スポーツボトル", 
    "美術品のフレーム", "メタルパーツ（機械の一部）", "陶磁器", "木製の楽器", 
    "高級タバコケース", "ビリヤードのキュー", "船の部品", "武道の装備", 
    "楽器の金属部分", "医療機器", "スポーツ用具（クラブなど）", "カメラのボディ", 
    "音響機器", "装飾的な金属パーツ", "磨き上げられた真鍮製品", "釣り具", 
    "高級ワインのボトル", "名刺入れ", "電気器具", "金属製の家具部品", "高級な鍵", 
    "アートのフレーム", "スポーツのメダル", "車のホイールリム", "歴史的な硬貨", 
    "装飾的な宝飾品", "高級時計のケース"
]

# cogを作成
class command(commands.Cog): # commandはcogの名前(ファイル名と同じにすると良い)
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    def get_db_connection(self):
        """データベースへの接続を取得する"""
        return sqlite3.connect(db_name)

    @commands.command()
    async def migaku(self, ctx):
        migaku_item = random.choice(items)
        await ctx.reply(f'今日は**{migaku_item}**を磨きましょう')







        # ===== ここから database_manager.py の内容を統合 =====

    # ユーザー登録・更新コマンド
    @app_commands.command(name="name", description="ユーザー名の登録・更新")
    @app_commands.describe(name="ゲームの名前等お好みで")
    async def username(self, interaction: discord.Interaction, name: str):
        user_id = interaction.user.id #DiscordのuserID(18桁)を取得

        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()

            # INSERT OR REPLACE を使うと、user_idがなければ新規追加、あれば更新(REPLACE)してくれる
            # これを "UPSERT" (UPDATE or INSERT) と呼ぶ
            cursor.execute(
                "INSERT OR REPLACE INTO users (user_id, username) VALUES (?, ?)",
                (user_id, name)
            )
            conn.commit()
            await interaction.response.send_message(f"{name}を登録・更新", ephemeral=True)
        
        except sqlite3.Error as e:
            await interaction.response.send_message(f"Database Error: {e}", ephemeral=True)
        finally:
            if conn:
                conn.close()

    # ユーザー情報の登録・更新コマンド
    @app_commands.command(name="rank", description="ウデマエ(+XP)の登録・更新")
    @app_commands.describe(udemae="udemae:c-, A, S+(数字なし), xp:Xパワー")
    async def userrank(self, interaction: discord.Interaction, udemae: str, xp:int = None):
        user_id = interaction.user.id #DiscordのuserID(18桁)を取得
        rank = udemae

        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()

            # 1. まずユーザーが存在するか確認する
            cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
            data = cursor.fetchone()

            # 2. ユーザーが存在しない場合は、先に名前を登録するように促す
            if data is None:
                await interaction.response.send_message("まだ名前が登録されていません。`/name`で先に名前を登録してください。", ephemeral=True)
                return

            # 3. ユーザーが存在する場合、UPDATE文でrankとxpだけを更新する
            cursor.execute(
                "UPDATE users SET rank = ?, xp = ? WHERE user_id = ?",
                (udemae, xp, user_id)
            )

            conn.commit()
            await interaction.response.send_message(f"ウデマエを{rank},xpを{xp}に更新", ephemeral=True)
        
        except sqlite3.Error as e:
            await interaction.response.send_message(f"Database Error: {e}", ephemeral=True)
        finally:
            if conn:
                conn.close()


    # ユーザー情報参照コマンド
    @app_commands.command(name="profile", description="ユーザー情報の表示")
    @app_commands.describe(user="情報を表示したいユーザー（任意）")
    async def profile(self, interaction: discord.Interaction, user: discord.Member = None):
        # userが指定されなかった場合は、コマンド実行者本人を対象とする
        target_user = user or interaction.user
        
        try:
            conn = self.get_db_connection()
            # Rowオブジェクトとして結果を取得できるようにする
            conn.row_factory = sqlite3.Row 
            cursor = conn.cursor()

            # データを参照する (SELECT)
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (target_user.id,))
            user_data = cursor.fetchone() # 条件に合う最初の1行を取得

            if user_data is None:
                await interaction.response.send_message(f"{target_user.display_name}さんはまだ登録されていません。\n`/register`コマンドで登録してください。", ephemeral=True)
                return

            '''
            # Embedを使ってきれいに表示
            embed = discord.Embed(
                title=f"{user_data['username']}のプロフィール",
                color=discord.Color.blue()
            )
            embed.set_thumbnail(url=target_user.display_avatar.url)
            embed.add_field(name="Rank", value=user_data['rank'], inline=True)
            embed.add_field(name="XP", value=user_data['xp'], inline=True)
            embed.add_field(name="Rate", value=user_data['rate'], inline=True)
            embed.set_footer(text=f"Discord User: {target_user.display_name}")

            await interaction.response.send_message(embed=embed)
            '''
            # NotificationCogを取得
            notification_cog = self.bot.get_cog("NotificationCog")
            if notification_cog:
                # NotificationCogのメソッドを呼び出してEmbedを作成
                embed = notification_cog.create_profile_embed(user_data, target_user)
                await interaction.response.send_message(embed=embed, ephemeral=True)
            else:
                # もしCogの取得に失敗した場合
                await interaction.response.send_message("エラー: Embed作成機能の読み込みに失敗しました。", ephemeral=True)

        except sqlite3.Error as e:
            await interaction.response.send_message(f"データベースエラーが発生しました: {e}", ephemeral=True)
        finally:
            if conn:
                conn.close()







async def setup(bot: commands.Bot):
    await bot.add_cog(command(bot))