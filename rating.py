import z3

def balance_teams(players: list):
    """
    プレイヤーのリストを受け取り、Z3ソルバを使って
    2つのチームに均等に振り分ける関数。

    Args:
        players (list): (username, rate) のタプルが入ったリスト。

    Returns:
        成功した場合: (チームAのリスト, チームBのリスト, レート差) のタプル。
        失敗した場合: None。
    """
    if len(players) < 2:
        return None

    # Z3の最適化ソルバを準備
    opt = z3.Optimize()

    # 各プレイヤーがチームAにいるかどうかのブール変数を用意
    player_vars = [z3.Bool(f"p_{i}") for i in range(len(players))]

    # 制約：チームAの人数は全体の半分（切り捨て）とする
    team_a_size = len(players) // 2
    opt.add(z3.Sum([z3.If(p, 1, 0) for p in player_vars]) == team_a_size)

    # 各チームの合計レートを計算
    team_a_rate = z3.Sum([z3.If(player_vars[i], players[i][1], 0) for i in range(len(players))])
    team_b_rate = z3.Sum([z3.If(player_vars[i], 0, players[i][1]) for i in range(len(players))])

    # 最適化目標：チーム間のレート差の絶対値を最小にする
    rate_diff_expr = z3.Abs(team_a_rate - team_b_rate)
    opt.minimize(rate_diff_expr)

    # 解を探索
    if opt.check() == z3.sat:
        model = opt.model()
        team_a = []
        team_b = []
        # 結果を元にチーム分け
        for i, player in enumerate(players):
            if model.evaluate(player_vars[i]):
                team_a.append(player)
            else:
                team_b.append(player)

        # 各チームの合計レートを計算
        total_rate_a = sum(p[1] for p in team_a)
        total_rate_b = sum(p[1] for p in team_b)
        rate_diff = abs(total_rate_a - total_rate_b)
        
        return team_a, team_b, rate_diff
    else:
        return None