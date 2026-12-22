# -*- coding: utf-8 -*-
"""
《东方遗韵 · 数字非遗展厅》
程序设计基础（Python）AI 辅助开发实训作品

代码分为三段：
  1. 数据段 ：展品信息统一存放在列表 + 字典（GALLERY），新增展品只需追加一条记录。
  2. 逻辑段 ：分类筛选、关键词检索、点赞计数、统计面板等可复用函数。
  3. 界面段 ：封面、卡片墙、详情、数据面板等页面渲染（Streamlit）。

运行方式：
    pip install -r requirements.txt
    streamlit run app.py
"""

import json
from pathlib import Path

import streamlit as st

# ----------------------------------------------------------------------------
# 全局路径配置：图片统一放在 assets 目录，文件名与路径全部使用英文
# ----------------------------------------------------------------------------
BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
LIKES_FILE = DATA_DIR / "likes.json"

# ----------------------------------------------------------------------------
# 1. 数据段：展品字典列表
#    字段说明：
#      id       展品唯一编号
#      title    展品名称
#      category 所属类别（用于分类筛选）
#      tool     创作工具 / 表现形式
#      author   作者 / 来源
#      image    图片文件名（位于 assets 目录）
#      tags     关键词标签（用于检索）
#      desc     创作说明（详情页展示）
# ----------------------------------------------------------------------------
GALLERY = [
    {
        "id": 1,
        "title": "戏曲 · 旦角",
        "category": "表演艺术",
        "tool": "舞台影像 / 后期调色",
        "author": "传统戏曲",
        "image": "opera.jpg",
        "tags": ["戏曲", "旦角", "水袖", "国粹"],
        "desc": "勒头贴钿、凤冠珠翠，水袖轻扬之间，唱、念、做、打融于一帧。"
                "画面以暖红舞台光勾勒东方身段之美，定格国粹戏曲的含蓄与典雅。",
    },
    {
        "id": 2,
        "title": "英歌潮韵",
        "category": "表演艺术",
        "tool": "民俗摄影 / 动态定格",
        "author": "潮汕英歌舞",
        "image": "yingge.jpg",
        "tags": ["英歌", "潮汕", "非遗", "舞蹈", "锣鼓"],
        "desc": "脸谱彩绘、双槌翻飞，彩带在身侧旋成弧线。潮汕英歌舞融南派武技、"
                "舞蹈与锣鼓于一体，舞步生风，是一代代人守护下来的民俗温度。",
    },
    {
        "id": 3,
        "title": "岭南醒狮",
        "category": "表演艺术",
        "tool": "民俗摄影 / 高桩场景",
        "author": "岭南醒狮",
        "image": "lion.jpg",
        "tags": ["醒狮", "舞狮", "岭南", "节庆", "鼓乐"],
        "desc": "融武术、舞蹈与鼓乐于一炉，醒狮以昂扬姿态腾跃高桩。"
                "红绒金饰间，把吉祥、奋进与团圆的祈愿，舞进每一次节庆之中。",
    },
    {
        "id": 4,
        "title": "傩戏",
        "category": "表演艺术",
        "tool": "面具造型 / 场景复原",
        "author": "傩舞傩戏",
        "image": "nuo.jpg",
        "tags": ["傩戏", "面具", "祭祀", "非遗", "驱邪"],
        "desc": "狞厉而华美的木雕面具，长缨招展、队列旋行。傩戏源于古老祭祀，"
                "驱邪纳吉，被称为中国非物质文化遗产的活化石，火光映照下气势庄严。",
    },
    {
        "id": 5,
        "title": "千里江山",
        "category": "丹青壁画",
        "tool": "青绿山水 / 数字绘景",
        "author": "古画意境再创作",
        "image": "landscape.jpg",
        "tags": ["山水", "青绿", "千里江山", "国画", "绢本"],
        "desc": "取法《千里江山图》意境，石青、石绿层层晕染，层峦叠嶂、洲渚桥亭。"
                "长卷式构图铺展东方山水的辽阔与温润，绢黄底色沉淀千年画意。",
    },
    {
        "id": 6,
        "title": "敦煌飞天",
        "category": "丹青壁画",
        "tool": "壁画风格 / 数字绘景",
        "author": "莫高窟艺术",
        "image": "dunhuang.jpg",
        "tags": ["敦煌", "飞天", "壁画", "丝路", "洞窟"],
        "desc": "丝路明珠，艺术圣地。飞天衣袂飘举，矿物颜料与沙丘驼队并置，"
                "崖壁洞窟间留存着中古丝绸之路上的色彩、信仰与想象。",
    },
    {
        "id": 7,
        "title": "非遗木雕",
        "category": "传统工艺",
        "tool": "手工雕刻 / 深浅浮雕",
        "author": "民间木雕匠人",
        "image": "woodcarving.jpg",
        "tags": ["木雕", "雕刻", "匠心", "工艺", "浮雕"],
        "desc": "心无旁骛，一刀一刻皆为匠心。刀尖在木纹间起落，深浅浮雕勾勒人物楼宇，"
                "指尖上的艺术，把时间与耐心刻进每一道起伏的肌理。",
    },
    {
        "id": 8,
        "title": "青釉瓷器",
        "category": "传统工艺",
        "tool": "釉色器物 / 静物摄影",
        "author": "传统制瓷工艺",
        "image": "porcelain.jpg",
        "tags": ["瓷器", "青釉", "窑火", "陶瓷", "宋瓷"],
        "desc": "千年窑火，泥火铸华章。天青釉色温润如玉，器型极简舒展，"
                "梅枝与远山衬出宋式审美——以最克制的釉色，承载最悠长的东方气韵。",
    },
    {
        "id": 9,
        "title": "剪纸龙纹",
        "category": "传统工艺",
        "tool": "剪纸 / 镂空纹样",
        "author": "民间剪纸",
        "image": "papercut.jpg",
        "tags": ["剪纸", "龙", "镂空", "红纸", "传承"],
        "desc": "红纸为底，剪刻成龙，鳞爪连绵、纹样婉转。这是剪纸艺术的数字化保护，"
                "也是把指尖民间技艺，接入当代传播与收藏的一次尝试。",
    },
]

# 全部类别（从数据中自动收集，保持顺序）
CATEGORIES = []
for item in GALLERY:
    if item["category"] not in CATEGORIES:
        CATEGORIES.append(item["category"])


# ----------------------------------------------------------------------------
# 2. 逻辑段：可复用函数
# ----------------------------------------------------------------------------
def load_likes() -> dict:
    """读取本地点赞记录（JSON 文件），刷新页面后仍保持计数。"""
    if LIKES_FILE.exists():
        try:
            return json.loads(LIKES_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def save_likes(likes: dict) -> None:
    """把点赞计数写回本地 JSON 文件。"""
    LIKES_FILE.write_text(
        json.dumps(likes, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def filter_items(keyword: str, selected_cats: list) -> list:
    """
    按“类别多选 + 关键词检索”过滤展品。
    - 类别：选中多个类别时取并集；未选中则视为全部类别。
    - 关键词：匹配名称、作者、标签（不区分大小写）。
    """
    result = []
    kw = keyword.strip().lower()
    for item in GALLERY:
        # 条件判断一：类别筛选
        if selected_cats and item["category"] not in selected_cats:
            continue
        # 条件判断二：关键词检索
        if kw:
            haystack = " ".join(
                [item["title"], item["author"], item["category"], *item["tags"]]
            ).lower()
            if kw not in haystack:
                continue
        result.append(item)
    return result


def count_by_category(items: list) -> dict:
    """统计给定展品集合中各类别的数量，返回 {类别: 数量}。"""
    stats = {cat: 0 for cat in CATEGORIES}
    for item in items:
        stats[item["category"]] += 1
    return stats


# ----------------------------------------------------------------------------
# 主题样式（深色 / 浅色）：默认深色，黑红渐变背景 + 东方美学配色
# ----------------------------------------------------------------------------
DARK_THEME = {
    "bg": "linear-gradient(160deg, #0a0507 0%, #1a0709 45%, #2b0a0c 100%)",
    "card_bg": "rgba(30, 12, 14, 0.82)",
    "card_border": "rgba(200, 50, 43, 0.35)",
    "text": "#f3e9e2",
    "text_sub": "#c9b6ac",
    "accent": "#e0463a",
    "gold": "#d9a441",
    "hero_mask": "rgba(10, 5, 7, 0.55)",
    "dialog_bg": "#1a0b0d",
}

LIGHT_THEME = {
    "bg": "linear-gradient(160deg, #f7ece7 0%, #f3d9d4 55%, #eec9c3 100%)",
    "card_bg": "rgba(255, 251, 248, 0.9)",
    "card_border": "rgba(160, 40, 36, 0.25)",
    "text": "#2b1416",
    "text_sub": "#6b4a48",
    "accent": "#c8322b",
    "gold": "#b8862f",
    "hero_mask": "rgba(247, 236, 231, 0.45)",
    "dialog_bg": "#fffaf7",
}


def inject_css(theme: dict) -> None:
    """把全局样式注入页面：背景渐变、卡片、标题、按钮、滚动条等。"""
    css = f"""
    <style>
      .stApp {{
        background: {theme['bg']};
        color: {theme['text']};
      }}
      /* 侧边栏跟随深色主题，并保证文字对比度 */
      .stSidebar, .stSidebar > div {{
        background: {theme['card_bg']};
        color: {theme['text']};
      }}
      [data-testid="stSidebar"] p,
      [data-testid="stSidebar"] label,
      [data-testid="stSidebar"] span {{
        color: {theme['text']};
      }}
      /* 主区域内单选 / 复选文字颜色 */
      .stRadio label p, .stMultiSelect label p, .stTextInput label p,
      [data-testid="stWidgetLabel"] p {{
        color: {theme['text']};
      }}
      /* 展开面板与输入框可读性 */
      [data-testid="stExpander"] summary p {{ color: {theme['text']}; }}
      [data-testid="stExpander"] details {{ background: {theme['card_bg']}; }}
      /* 详情弹窗：跟随当前主题，避免默认白底与深色展厅割裂 */
      div[data-testid="stDialog"] > div,
      div[data-testid="stDialog"] section {{
        background: {theme['dialog_bg']};
        border-color: {theme['card_border']};
        color: {theme['text']};
      }}
      div[data-testid="stDialog"] h2,
      div[data-testid="stDialog"] p,
      div[data-testid="stDialog"] span,
      div[data-testid="stDialog"] strong,
      div[data-testid="stDialog"] label {{
        color: {theme['text']};
      }}
      div[data-testid="stDialog"] button {{
        background: transparent;
        border-color: {theme['card_border']};
      }}
      div[data-testid="stDialog"] svg {{
        fill: {theme['text']};
        color: {theme['text']};
      }}
      /* 顶部留白与容器 */
      .block-container {{ padding-top: 2rem; max-width: 1280px; }}
      /* 序厅：横版标题区 */
      .hero {{
        position: relative;
        border-radius: 24px;
        padding: 40px 32px 34px;
        border: 1px solid {theme['card_border']};
        background: {theme['card_bg']};
        text-align: center;
      }}
      .hero-inner {{ position: relative; z-index: 1; }}
      .hero-seal {{
        display: inline-flex; align-items: center; justify-content: center;
        width: 46px; height: 46px; border-radius: 10px;
        background: {theme['accent']}; color: #f8efe9;
        font-family: "STKaiti", "KaiTi", serif; font-size: 22px;
        box-shadow: 0 6px 18px rgba(200,50,43,.4);
        vertical-align: middle; margin-right: 14px;
      }}
      .hero-title-line {{
        display: flex; align-items: center; justify-content: center; gap: 10px;
        flex-wrap: nowrap;
      }}
      .hero h1 {{
        font-family: "STKaiti", "KaiTi", "SimSun", serif;
        letter-spacing: 0.14em;
        margin: 0;
        font-size: 52px;
        line-height: 1.2;
        color: {theme['text']};
        white-space: nowrap;
      }}
      .hero .subtitle {{
        color: {theme['gold']}; letter-spacing: 0.32em; font-size: 14px; margin-top: 14px;
      }}
      /* 横版主视觉图 */
      .hero-banner {{
        display: block; width: 100%; border-radius: 22px;
        border: 1px solid {theme['card_border']};
        box-shadow: 0 18px 42px rgba(0,0,0,.35);
      }}
      /* 图下策展导言 */
      .intro-block {{
        max-width: 980px; margin: 26px auto 0; text-align: center;
      }}
      .intro-label {{
        color: {theme['gold']}; letter-spacing: 0.3em; font-size: 13px; margin-bottom: 10px;
      }}
      .intro-block p {{
        color: {theme['text_sub']}; line-height: 2.0; font-size: 16px; margin: 0;
        text-align: justify; text-justify: inter-ideograph;
      }}
      @media (max-width: 900px) {{
        .hero h1 {{ font-size: 30px; letter-spacing: 0.06em; white-space: normal; }}
        .hero-seal {{ width: 34px; height: 34px; font-size: 17px; margin-right: 8px; }}
      }}
      /* 卡片 */
      .art-card {{
        background: {theme['card_bg']};
        border: 1px solid {theme['card_border']};
        border-radius: 18px; overflow: hidden;
        transition: transform .25s ease, box-shadow .25s ease;
        height: 100%;
      }}
      .art-card:hover {{
        transform: translateY(-6px);
        box-shadow: 0 16px 34px rgba(0,0,0,.45);
      }}
      .art-card img {{ width: 100%; height: 200px; object-fit: cover; display: block; }}
      .art-card-body {{ padding: 16px 18px 18px; }}
      .art-card-title {{ font-size: 19px; font-weight: 700; color: {theme['text']}; }}
      .art-card-cat {{
        display: inline-block; margin-top: 8px; padding: 3px 12px;
        border-radius: 999px; font-size: 12px; color: {theme['gold']};
        border: 1px solid {theme['card_border']};
      }}
      /* 通用文本 */
      .section-title {{
        font-family: "STKaiti", "KaiTi", serif; font-size: 26px;
        letter-spacing: 0.1em; margin: 34px 0 16px; color: {theme['text']};
      }}
      .muted {{ color: {theme['text_sub']}; }}
      .detail-title {{
        font-family: "STKaiti", "KaiTi", serif; font-size: 24px;
        letter-spacing: 0.1em; margin: 0 0 10px; color: {theme['text']};
      }}
      .stat-num {{ font-size: 34px; font-weight: 800; color: {theme['accent']}; }}
      /* 按钮 */
      .stButton > button {{
        border-radius: 12px; border: 1px solid {theme['card_border']};
        background: {theme['card_bg']}; color: {theme['text']};
      }}
      .stButton > button:hover {{ border-color: {theme['accent']}; color: {theme['gold']}; }}
      /* 数据面板占比条 */
      .bar-track {{ background: rgba(128,128,128,.18); border-radius: 999px; height: 12px; overflow: hidden; }}
      .bar-fill {{ height: 100%; border-radius: 999px;
        background: linear-gradient(90deg, {theme['accent']}, {theme['gold']}); }}
      /* 纯 CSS 柱状图 */
      .bar-col {{ display: flex; flex-direction: column; align-items: center; height: 200px; justify-content: flex-end; }}
      .bar-col-value {{ font-weight: 700; color: {theme['gold']}; margin-bottom: 6px; }}
      .bar-col-bar {{ width: 55%; border-radius: 10px 10px 4px 4px;
        background: linear-gradient(180deg, {theme['accent']}, {theme['gold']});
        min-height: 4px; }}
      .bar-col-label {{ margin-top: 8px; font-size: 13px; color: {theme['text_sub']}; }}
      /* 详情弹窗式容器 */
      .detail-box {{
        background: {theme['card_bg']}; border: 1px solid {theme['card_border']};
        border-radius: 22px; padding: 28px; margin-top: 24px;
      }}
      /* 滚动条 */
      ::-webkit-scrollbar {{ width: 8px; }}
      ::-webkit-scrollbar-thumb {{ background: {theme['accent']}; border-radius: 8px; }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# 3. 界面段：页面渲染
# ----------------------------------------------------------------------------
def init_session_state() -> None:
    """初始化会话状态：当前选中展品、主题、点赞记录。"""
    if "selected_id" not in st.session_state:
        st.session_state.selected_id = None
    if "theme" not in st.session_state:
        # 默认深色模式（黑红渐变）
        st.session_state.theme = "dark"
    if "likes" not in st.session_state:
        st.session_state.likes = load_likes()


def show_image(path, caption=None) -> None:
    """按版本兼容的方式渲染图片（新版用 width='stretch'，旧版退回 use_column_width）。"""
    try:
        st.image(str(path), width="stretch", caption=caption)
    except TypeError:
        st.image(str(path), use_column_width=True, caption=caption)


def render_hero() -> None:
    """序厅：横版标题 → 横版主视觉 → 策展导言（上下级结构）。"""
    # 一级：横版标题区
    st.markdown(
        """
        <div class="hero">
          <div class="hero-inner">
            <div class="hero-title-line">
              <span class="hero-seal">韵</span>
              <h1>东方遗韵 · 数字非遗展厅</h1>
            </div>
            <div class="subtitle">千年传承　潮韵生辉</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 二级：横版主视觉图
    st.markdown('<div style="margin-top:18px;"></div>', unsafe_allow_html=True)
    show_image(ASSETS_DIR / "dunhuang.jpg", caption="丝路明珠 · 敦煌飞天　|　东方遗韵主视觉")

    # 三级：图下的策展导言
    st.markdown(
        """
        <div class="intro-block">
          <div class="intro-label">策 展 导 言</div>
          <p>
            本展厅以「传统艺术的当代表达」为主题，遴选戏曲、英歌、醒狮、傩戏等表演艺术，
            青绿山水、敦煌壁画等丹青名篇，以及木雕、瓷器、剪纸等传统工艺，共九件作品。
            它们从舞台、绢本与匠人指尖走来，借由数字影像与交互浏览，让东方美学在今天依然鲜活动人。
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_filters() -> tuple:
    """控制栏：分类筛选（默认“全部”）+ 关键词搜索 + 多选筛选，返回关键词与生效类别列表。"""
    st.markdown('<div class="section-title">览 · 分区浏览</div>', unsafe_allow_html=True)
    col_cat, col_kw = st.columns([1.4, 1])
    with col_cat:
        # 基础要求：默认“全部”，另设各类别，点击后只显示该类展品
        single = st.radio(
            "按类别浏览",
            options=["全部"] + CATEGORIES,
            index=0,
            horizontal=True,
        )
    with col_kw:
        keyword = st.text_input(
            "关键词检索",
            placeholder="输入名称 / 标签，如：醒狮、瓷器、敦煌",
        )

    # 进阶要求：可同时勾选多个类别（留空表示不启用多选）
    with st.expander("多选筛选（进阶功能）"):
        multi_cats = st.multiselect(
            "可同时选择多个类别",
            options=CATEGORIES,
            default=[],
            help="勾选多个类别后取并集，与上方单选、关键词检索叠加生效。",
        )

    # 生效类别：多选优先，其次单选，最后为全部
    if multi_cats:
        active_cats = multi_cats
    elif single != "全部":
        active_cats = [single]
    else:
        active_cats = []
    return keyword, active_cats


def render_panel(items: list) -> None:
    """数据面板：展品总数、各类别数量、柱状图与占比条（随筛选结果变化）。"""
    stats = count_by_category(items)
    total = len(items)

    st.markdown('<div class="section-title">数 · 数据面板</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="stat-num">{total}</div><div class="muted">当前展品总数</div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="stat-num">{len(CATEGORIES)}</div><div class="muted">参展类别数量</div>', unsafe_allow_html=True)
    top_cat = max(stats, key=stats.get) if stats else "—"
    c3.markdown(f'<div class="stat-num">{top_cat}</div><div class="muted">作品最多的类别</div>', unsafe_allow_html=True)

    if total > 0:
        # 柱状图：纯 HTML/CSS 手绘，按列逐根渲染，不依赖 altair/pyarrow，也不引入 plotly
        max_count = max(stats.values()) if stats else 1
        bar_cols = st.columns(len(CATEGORIES))
        for col, cat in zip(bar_cols, CATEGORIES):
            value = stats[cat]
            height = int(value / max_count * 100) if max_count else 0
            col.markdown(
                f'<div class="bar-col"><div class="bar-col-value">{value}</div>'
                f'<div class="bar-col-bar" style="height:{height}%;"></div>'
                f'<div class="bar-col-label">{cat}</div></div>',
                unsafe_allow_html=True,
            )

        # 占比条：可视化各类别占比
        st.markdown('<div class="muted" style="margin:16px 0 10px;">类别占比</div>', unsafe_allow_html=True)
        for cat in CATEGORIES:
            pct = stats[cat] / total * 100
            st.markdown(
                f"""
                <div style="margin-bottom:12px;">
                  <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                    <span>{cat}</span><span class="muted">{stats[cat]} 件 · {pct:.1f}%</span>
                  </div>
                  <div class="bar-track"><div class="bar-fill" style="width:{pct:.1f}%;"></div></div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_card_wall(items: list) -> None:
    """卡片墙：由循环批量生成，每张卡片含图片、名称、类别与详情按钮。"""
    if not items:
        st.info("当前筛选条件下暂无展品，试试更换关键词或类别。")
        return

    cols = st.columns(3)
    for index, item in enumerate(items):
        col = cols[index % 3]
        with col:
            img_path = ASSETS_DIR / item["image"]
            # 卡片图片走 Streamlit 媒体接口渲染（本地绝对路径不能直接写进 HTML <img>）
            st.markdown('<div class="art-card">', unsafe_allow_html=True)
            st.image(str(img_path), width="stretch", caption=item["title"])
            st.markdown(
                f'<div class="art-card-body">'
                f'<div class="art-card-title">{item["title"]}</div>'
                f'<span class="art-card-cat">{item["category"]}</span></div>',
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                if st.button("查看详情", key=f"detail_{item['id']}"):
                    st.session_state.selected_id = item["id"]
                    st.rerun()
            with btn_col2:
                likes = st.session_state.likes
                count = likes.get(str(item["id"]), 0)
                if st.button(f"❤ 点赞 {count}", key=f"like_{item['id']}"):
                    likes[str(item["id"])] = count + 1
                    st.session_state.likes = likes
                    save_likes(likes)
                    st.rerun()


def _detail_content(item: dict) -> None:
    """详情内容：作品名、大图、类别、表现形式、来源、点赞、创作说明与标签。"""
    img_path = ASSETS_DIR / item["image"]
    likes = st.session_state.likes.get(str(item["id"]), 0)

    st.markdown(
        f'<div class="detail-title">{item["title"]}</div>',
        unsafe_allow_html=True,
    )
    st.image(str(img_path), width="stretch")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**类别**：{item['category']}")
        st.markdown(f"**表现形式**：{item['tool']}")
    with c2:
        st.markdown(f"**来源**：{item['author']}")
        st.markdown(f"**点赞**：❤ {likes}")
    st.markdown("**创作说明**")
    st.markdown(f'<p class="muted" style="line-height:1.9;">{item["desc"]}</p>', unsafe_allow_html=True)
    tag_html = "　".join(f"#{t}" for t in item["tags"])
    st.markdown(f'<div class="muted">{tag_html}</div>', unsafe_allow_html=True)


# 弹窗模式：Streamlit 1.31+ 提供 st.dialog，点击详情直接弹出独立窗口，无需滚到页面底部
if hasattr(st, "dialog"):

    @st.dialog("赏 · 展品详情", width="large")
    def render_detail_dialog(item: dict) -> None:
        _detail_content(item)
        if st.button("关闭", key="close_dialog"):
            st.session_state.selected_id = None
            st.rerun()

else:
    render_detail_dialog = None  # 低版本 Streamlit 退化为页面内展开


def render_detail_inline(item: dict) -> None:
    """低版本 Streamlit 的降级方案：在页面内展开详情。"""
    st.markdown('<div class="detail-box">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title" style="margin-top:0;">赏 · {item["title"]}</div>', unsafe_allow_html=True)
    _detail_content(item)
    if st.button("关闭并返回列表", key="close_detail"):
        st.session_state.selected_id = None
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def render_detail() -> None:
    """根据当前选中展品，以弹窗或页面内方式展示详情。"""
    if st.session_state.selected_id is None:
        return

    item = next((x for x in GALLERY if x["id"] == st.session_state.selected_id), None)
    if not item:
        return

    if render_detail_dialog is not None:
        render_detail_dialog(item)
    else:
        render_detail_inline(item)


def render_epilogue() -> None:
    """结语：完成序厅—分区—结语的完整叙事结构。"""
    st.markdown(
        """
        <div class="section-title">悟 · 结语</div>
        <p class="muted" style="line-height:1.9;">
          从一方舞台到一卷山水，从一刀木纹到一抹天青釉色，非遗并非陈列在玻璃柜中的过去式，
          而是仍被双手延续、被影像记录、被年轻人重新讲述的活的传统。数字展厅所做的，
          是为这些东方美学留出一处可浏览、可回味的当代空间——让传统在今天依然鲜活动人。
        </p>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="东方遗韵 · 数字非遗展厅",
        page_icon="🏮",
        layout="wide",
    )
    init_session_state()

    # 主题切换：默认深色（黑红渐变），可切到浅色
    theme_name = st.sidebar.radio("外观主题", ["深色模式", "浅色模式"], index=0)
    st.session_state.theme = "dark" if theme_name == "深色模式" else "light"
    theme = DARK_THEME if st.session_state.theme == "dark" else LIGHT_THEME
    inject_css(theme)

    render_hero()
    keyword, selected_cats = render_filters()
    items = filter_items(keyword, selected_cats)
    render_panel(items)
    render_card_wall(items)
    render_detail()
    render_epilogue()


if __name__ == "__main__":
    main()
