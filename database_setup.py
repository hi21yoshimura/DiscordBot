import sqlite3

# データベースファイル名
db_name = 'user_data.db'

# データベースに接続（ファイルがなければ新規作成される）
conn = sqlite3.connect(db_name)
cursor = conn.cursor()

# テーブルを作成するSQL文
# IF NOT EXISTS をつけると、すでにテーブルが存在していてもエラーにならない
create_table_query = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    rank TEXT DEFAULT 'c-',
    xp INTEGER DEFAULT 0,
    rate INTEGER DEFAULT 1000
);
"""

# SQLを実行
cursor.execute(create_table_query)

# 変更を保存（コミット）
conn.commit()

# 接続を閉じる
conn.close()

print(f"データベース '{db_name}' と users テーブルの準備が完了しました。")