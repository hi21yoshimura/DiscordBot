import discord
from discord.ext import commands
import datetime
import sqlite3
import z3

from discord.ui import View, button
from rating import balance_teams

# 通知を送信したいチャンネルのID
NOTICE_CHANNEL_ID = 1062947540493942794 # あなたのチャンネルIDに置き換えてください
DB_NAME = 'user_data.db'

# --- ここから新しいViewクラスを定義 ---
class RatingView(View):
    def __init__(self):
        super().__init__(timeout=None) # タイムアウトを無効化

    def get_db_connection(self):
        """データベースへの接続を取得する"""
        return sqlite3.connect(DB_NAME)

    # "WIN!" ボタン
    @button(label="WIN!", style=discord.ButtonStyle.success, custom_id="rating_view:win")
    async def win_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_id = interaction.user.id
        conn = None
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()

            # ユーザーが存在するか確認
            cursor.execute("SELECT rate FROM users WHERE user_id = ?", (user_id,))
            data = cursor.fetchone()

            if data is None:
                await interaction.response.send_message("まだ名前が登録されていません。`/name`で登録してください。", ephemeral=True)
                return
            # レートを+10する
            cursor.execute("UPDATE users SET rate = rate + 10 WHERE user_id = ?", (user_id,))
            conn.commit()
            # 更新後のレートを取得
            cursor.execute("SELECT rate FROM users WHERE user_id = ?", (user_id,))
            new_rate = cursor.fetchone()[0]
            await interaction.response.send_message(f"勝利！レートが+10されました。現在のレート: **{new_rate}**", ephemeral=True)

        except sqlite3.Error as e:
            await interaction.response.send_message(f"データベースエラー: {e}", ephemeral=True)
        finally:
            if conn:
                conn.close()

    # "LOSE..." ボタン
    @button(label="LOSE...", style=discord.ButtonStyle.danger, custom_id="rating_view:lose")
    async def lose_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_id = interaction.user.id
        conn = None
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()

            # ユーザーが存在するか確認
            cursor.execute("SELECT rate FROM users WHERE user_id = ?", (user_id,))
            data = cursor.fetchone()

            if data is None:
                await interaction.response.send_message("まだ名前が登録されていません。`/name`で登録してください。", ephemeral=True)
                return
            # レートを-10する
            cursor.execute("UPDATE users SET rate = rate - 10 WHERE user_id = ?", (user_id,))
            conn.commit()
            # 更新後のレートを取得
            cursor.execute("SELECT rate FROM users WHERE user_id = ?", (user_id,))
            new_rate = cursor.fetchone()[0]
            await interaction.response.send_message(f"敗北...レートが-10されました。現在のレート: **{new_rate}**", ephemeral=True)
        
        except sqlite3.Error as e:
            await interaction.response.send_message(f"データベースエラー: {e}", ephemeral=True)
        finally:
            if conn:
                conn.close()

    #"Matching"ボタン
    @button(label="チーム分け", style=discord.ButtonStyle.primary, custom_id="rating_view:matching")
    async def matching_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        conn = None
        try:
            # 1. データベースから全ユーザーの情報を取得
            conn = self.get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT username, rate FROM users WHERE username IS NOT NULL")
            players = cursor.fetchall()

            # 2. Rating.pyの関数を呼び出してチーム分けを実行
            result = balance_teams(players)

            # 3. 結果をテキストで出力
            if result:
                team_a, team_b, rate_diff = result
                total_rate_a = sum(p[1] for p in team_a)
                total_rate_b = sum(p[1] for p in team_b)

                embed = discord.Embed(title="⚔️ マッチング結果 ⚔️", color=discord.Color.gold())
                
                team_a_text = "\n".join([f"・{p[0]} (Rate: {p[1]})" for p in team_a]) or "N/A"
                team_b_text = "\n".join([f"・{p[0]} (Rate: {p[1]})" for p in team_b]) or "N/A"

                embed.add_field(name=f"🔵 チームA (合計 Rate: {total_rate_a})", value=team_a_text, inline=False)
                embed.add_field(name=f"🔴 チームB (合計 Rate: {total_rate_b})", value=team_b_text, inline=False)
                embed.set_footer(text=f"レート差: {rate_diff}")
                
                await interaction.followup.send(embed=embed, ephemeral=False)
            else:
                await interaction.followup.send("マッチングに必要な人数が足りないか、計算に失敗しました。", ephemeral=True)

        except sqlite3.Error as e:
            await interaction.followup.send(f"データベースエラー: {e}", ephemeral=True)
        finally:
            if conn:
                conn.close()

class NotificationCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.startup_message_sent = False # 複数回 on_ready が呼ばれても大丈夫なようにフラグを用意

    # Embedを作成する部分を独立したメソッドに
    def create_startup_embed(self) -> discord.Embed:
        """起動通知用のEmbedを作成する"""
        embed = discord.Embed(
            title="✅ 起動通知",
            description=f"{self.bot.user.name} が正常に起動しました。",
            color=0x00ff00, # 緑色
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )
        embed.set_thumbnail(url=self.bot.user.display_avatar.url)
        embed.add_field(name="起動時刻", value=discord.utils.format_dt(datetime.datetime.now(), style='F'), inline=False)
        embed.set_footer(text="Bot is running.")
        return embed

    def create_profile_embed(self, user_data: sqlite3.Row, target_user: discord.Member) -> discord.Embed:
        """プロフィール表示用のEmbedを作成する"""
        # command.pyからEmbed作成ロジックをここに移動
        embed = discord.Embed(
            title=f"{user_data['username']}のプロフィール",
            color=discord.Color.blue()
        )
        embed.set_thumbnail(url=target_user.display_avatar.url)
        embed.add_field(name="Rank", value=user_data['rank'], inline=True)
        embed.add_field(name="XP", value=user_data['xp'], inline=True)
        embed.add_field(name="Rate", value=user_data['rate'], inline=True)
        embed.set_footer(text=f"Discord User: {target_user.display_name}")
        return embed

    # on_readyイベントを監視するリスナー
    @commands.Cog.listener()
    async def on_ready(self):
        # 既にメッセージを送信済みの場合は何もしない
        if self.startup_message_sent:
            return

        # 指定されたIDのチャンネルオブジェクトを取得
        channel = self.bot.get_channel(NOTICE_CHANNEL_ID)
        
        if channel:
            # Embedを作成して送信
            embed = self.create_startup_embed()
            await channel.send(embed=embed, view=RatingView())
            self.startup_message_sent = True # 送信済みフラグを立てる
            print(f"{channel.name} に起動通知を送信しました。")
        else:
            print(f"エラー: チャンネルID {NOTICE_CHANNEL_ID} が見つかりません。")

# BotにCogを登録するためのsetup関数
async def setup(bot: commands.Bot):
    await bot.add_cog(NotificationCog(bot))