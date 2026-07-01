# server.py
from mcp.server.fastmcp import FastMCP
import random

# 1. 创建MCP服务器实例
mcp = FastMCP("WorldCup2026_Agent")

# 2. 模拟世界杯球队数据库
WORLD_CUP_DATA = {
    "巴西": {
        "教练": "多里瓦尔·儒尼奥尔",
        "核心球员": ["维尼修斯", "罗德里戈", "内马尔", "卡塞米罗", "马尔基尼奥斯"],
        "近5场": [("胜", "4-1"), ("胜", "2-0"), ("平", "1-1"), ("胜", "3-0"), ("负", "0-1")],
        "进球_近5场": 10,
        "失球_近5场": 3
    },
    "阿根廷": {
        "教练": "斯卡洛尼",
        "核心球员": ["梅西", "劳塔罗", "迪马利亚", "德保罗", "罗梅罗"],
        "近5场": [("胜", "2-1"), ("胜", "3-0"), ("胜", "1-0"), ("平", "2-2"), ("胜", "4-0")],
        "进球_近5场": 12,
        "失球_近5场": 3
    },
    "法国": {
        "教练": "德尚",
        "核心球员": ["姆巴佩", "格列兹曼", "琼阿梅尼", "萨利巴", "迈尼昂"],
        "近5场": [("胜", "3-1"), ("平", "1-1"), ("胜", "2-0"), ("负", "0-2"), ("胜", "4-2")],
        "进球_近5场": 10,
        "失球_近5场": 6
    },
    "英格兰": {
        "教练": "索斯盖特",
        "核心球员": ["凯恩", "贝林厄姆", "萨卡", "赖斯", "斯通斯"],
        "近5场": [("胜", "2-0"), ("平", "1-1"), ("胜", "3-1"), ("胜", "2-1"), ("平", "0-0")],
        "进球_近5场": 8,
        "失球_近5场": 3
    },
    "德国": {
        "教练": "纳格尔斯曼",
        "核心球员": ["穆夏拉", "维尔茨", "基米希", "哈弗茨", "吕迪格"],
        "近5场": [("胜", "3-2"), ("负", "1-2"), ("平", "2-2"), ("胜", "4-0"), ("胜", "2-1")],
        "进球_近5场": 12,
        "失球_近5场": 7
    }
}

# ========== 工具1：获取球队核心信息 ==========
@mcp.tool()
async def get_team_info(team_name: str) -> str:
    """获取世界杯球队的阵容名单、核心球员以及最近5场比赛的具体战绩。参数：team_name 球队名称。"""
    if team_name not in WORLD_CUP_DATA:
        return f"未找到球队 '{team_name}' 的数据，请检查拼写。可用球队：{', '.join(WORLD_CUP_DATA.keys())}"
    
    data = WORLD_CUP_DATA[team_name]
    matches_str = "\n".join([f"  {i+1}. {res} (比分 {score})" for i, (res, score) in enumerate(data["近5场"])])
    
    return f"""
    📋 球队：{team_name}
    👨‍🏫 主教练：{data['教练']}
    ⭐ 核心球员：{', '.join(data['核心球员'])}
    
    📊 近期战绩（近5场）：
    {matches_str}
    
    ⚽ 总进球：{data['进球_近5场']} | 总失球：{data['失球_近5场']}
    """

# ========== 工具2：预测胜负和比分 ==========
@mcp.tool()
async def predict_match(team_home: str, team_away: str) -> str:
    """根据两队的历史数据和近期状态，预测比赛的胜负结果和具体比分。参数：team_home 主队名称，team_away 客队名称。"""
    if team_home not in WORLD_CUP_DATA or team_away not in WORLD_CUP_DATA:
        return "错误：输入的球队名称不在数据库中，请确保拼写正确。"
    
    home = WORLD_CUP_DATA[team_home]
    away = WORLD_CUP_DATA[team_away]
    
    home_score = home["进球_近5场"] - home["失球_近5场"]
    away_score = away["进球_近5场"] - away["失球_近5场"]
    
    home_offense = home["进球_近5场"] / 5 * 1.2
    away_offense = away["进球_近5场"] / 5 * 1.2
    home_defense = home["失球_近5场"] / 5
    away_defense = away["失球_近5场"] / 5
    
    home_goals = round((home_offense * (1 - away_defense / 3)) * random.uniform(0.8, 1.2))
    away_goals = round((away_offense * (1 - home_defense / 3)) * random.uniform(0.8, 1.2))
    home_goals = max(0, home_goals)
    away_goals = max(0, away_goals)
    
    if home_goals > away_goals:
        result = f"预测结果：**{team_home}胜** 🔥"
    elif home_goals < away_goals:
        result = f"预测结果：**{team_away}胜** 🚀"
    else:
        result = "预测结果：**平局** 🤝"
    
    if home_score > away_score:
        analysis = f"{team_home}近期攻防状态明显优于对手，进攻火力充足。"
    elif home_score < away_score:
        analysis = f"{team_away}近期状态火热，攻防效率极高，有望反客为主。"
    else:
        analysis = "两队实力相当，近期状态不相上下，很可能陷入胶着。"
    
    return f"""
    🏆 对阵预测：{team_home} VS {team_away}
    
    📊 数据简析：
    - {team_home} 近5场净胜球：{home_score}
    - {team_away} 近5场净胜球：{away_score}
    - {analysis}
    
    🔮 预测比分：**{home_goals} : {away_goals}**
    {result}
    """

# ========== 🔥 关键修改：指定传输模式为 SSE ==========
if __name__ == "__main__":
    mcp.run(transport="sse")