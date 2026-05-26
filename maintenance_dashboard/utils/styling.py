"""Streamlit styling helpers."""

from __future__ import annotations


def inject_css(theme: str = "Dark", hero_image_uri: str | None = None) -> str:
    dark = theme == "Dark"
    bg = "#111915" if dark else "#eef4ee"
    panel = "rgba(15, 25, 22, 0.80)" if dark else "rgba(255, 255, 255, 0.88)"
    text = "#f8fafc" if dark else "#111827"
    muted = "#9fb0c8" if dark else "#64748b"
    border = "rgba(216, 201, 140, 0.26)" if dark else "rgba(48, 64, 50, 0.15)"
    accent = "#d5a520"
    hero_image = f"url('{hero_image_uri}')" if hero_image_uri else "none"
    page_background = (
        "radial-gradient(circle at 12% 4%, rgba(222,210,110,.24), transparent 20%), "
        "radial-gradient(circle at 84% 10%, rgba(61,117,87,.24), transparent 24%), "
        "linear-gradient(135deg, #17231f, #202d28 48%, #343725)"
        if dark
        else "radial-gradient(circle at 12% 4%, rgba(213,165,32,.12), transparent 22%), "
        "radial-gradient(circle at 84% 10%, rgba(72,132,98,.12), transparent 25%), "
        "linear-gradient(135deg, #f8faf5, #eef3ec 48%, #f5f1e4)"
    )
    sidebar_bg = "rgba(21, 31, 28, .96)" if dark else "rgba(252, 253, 249, .98)"
    chart_panel = (
        "linear-gradient(145deg, rgba(33,45,41,.92), rgba(21,30,27,.94))"
        if dark
        else "linear-gradient(145deg, rgba(255,255,255,.97), rgba(246,248,242,.95))"
    )

    return f"""
    <style>
    :root {{
        --app-bg: {bg};
        --panel: {panel};
        --text: {text};
        --muted: {muted};
        --border: {border};
        --accent: {accent};
    }}
    .stApp {{
        background:
            {page_background},
            repeating-linear-gradient(112deg, rgba(255,255,255,.055) 0 1px, transparent 1px 74px),
            var(--app-bg);
        background-size: 180% 180%, auto, auto;
        animation: commandDrift 18s ease-in-out infinite;
        color: var(--text);
    }}
    .block-container {{
        max-width: 1440px;
        padding-top: 1.25rem;
        padding-bottom: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }}
    [data-testid="stSidebar"] {{
        background: {sidebar_bg};
        border-right: 1px solid var(--border);
        box-shadow: 18px 0 60px rgba(0,0,0,.25);
    }}
    [data-testid="stSidebar"] {{
        color: #25352d;
    }}
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
        color: #25352d !important;
    }}
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="input"] > div,
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] textarea,
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
        background: #ffffff !important;
        border-color: #dbe4dd !important;
        color: #25352d !important;
    }}
    [data-testid="stSidebar"] [data-baseweb="select"] *,
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] textarea,
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] * {{
        color: #25352d !important;
    }}
    [data-testid="stSidebar"] [data-baseweb="tag"] {{
        background: #dcebdc !important;
        border: 1px solid #c9d9ca;
    }}
    [data-testid="stSidebar"] [data-baseweb="tag"] * {{
        color: #254b36 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploaderFile"],
    [data-testid="stSidebar"] [data-testid="stFileUploaderFile"] > div {{
        background: #f3f7f1 !important;
        color: #25352d !important;
    }}
    [data-testid="stSidebar"] svg {{
        color: #547164 !important;
        fill: currentColor;
    }}
    [data-testid="stSidebar"] button {{
        background: #f7faf6 !important;
        color: #25352d !important;
        border-color: #d5e0d7 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stExpander"] {{
        background: #ffffff;
        border: 1px solid #e2e8e1;
        border-radius: 10px;
        overflow: hidden;
    }}
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{
        color: #62746a !important;
    }}
    .hero {{
        position: relative;
        overflow: hidden;
        padding: 0;
        min-height: 232px;
        border: 1px solid var(--border);
        background:
            linear-gradient(90deg, rgba(4,12,8,.32), rgba(4,13,8,.08) 46%, rgba(4,12,8,.18)),
            linear-gradient(180deg, rgba(4,9,7,.04), rgba(4,8,7,.55)),
            {hero_image};
        background-size: cover;
        background-position: center;
        border-radius: 16px;
        box-shadow: 0 18px 48px rgba(30,38,27,.17), inset 0 1px 0 rgba(255,255,255,.18);
        backdrop-filter: blur(22px);
        margin-bottom: 1rem;
    }}
    .hero:before {{
        content: "";
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at 26% 69%, rgba(245,222,87,.22), transparent 17%),
                    radial-gradient(circle at 82% 29%, rgba(186,255,221,.16), transparent 12%),
                    repeating-linear-gradient(8deg, transparent 0 27px, rgba(125,211,176,.08) 28px 29px, transparent 30px);
        opacity: .70;
        pointer-events: none;
    }}
    .hero:after {{
        content: "";
        position: absolute;
        inset: 0;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,.12), transparent);
        transform: translateX(-100%);
        animation: scanline 5.5s ease-in-out infinite;
        pointer-events: none;
    }}
    .hero-content {{
        position: absolute;
        left: 1.45rem;
        bottom: 1.25rem;
        z-index: 4;
        max-width: 760px;
        padding: .75rem 1rem;
        border-left: 3px solid rgba(213,165,32,.95);
        background: linear-gradient(90deg, rgba(2,8,6,.58), rgba(2,8,6,.20), transparent);
        border-radius: 12px;
    }}
    .hero h1 {{
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.55rem, 2.4vw, 2.2rem);
        letter-spacing: 0;
        text-shadow: 0 4px 24px rgba(0,0,0,.65);
    }}
    .hero p {{
        color: #f0f4ee;
        margin: .35rem 0 0;
        font-size: .93rem;
        text-shadow: 0 3px 14px rgba(0,0,0,.65);
    }}
    .turbine {{
        position: absolute;
        z-index: 3;
        pointer-events: none;
        filter: drop-shadow(0 0 12px rgba(230,255,230,.55));
    }}
    .turbine-main {{
        right: 11.5%;
        top: 17%;
        width: 82px;
        height: 82px;
    }}
    .turbine-left {{
        left: 22%;
        top: 49%;
        width: 58px;
        height: 58px;
        opacity: .92;
    }}
    .rotor {{
        position: absolute;
        inset: 0;
        animation: spinBlade 3.5s linear infinite;
        transform-origin: 50% 50%;
    }}
    .blade {{
        position: absolute;
        left: 50%;
        top: 50%;
        width: 7px;
        height: 48%;
        background: linear-gradient(180deg, rgba(255,255,255,.96), rgba(180,230,218,.78));
        border-radius: 80% 80% 16% 16%;
        transform-origin: 50% 0;
        clip-path: polygon(50% 0, 100% 92%, 52% 100%, 0 92%);
    }}
    .blade.b1 {{ transform: translate(-50%, 0) rotate(0deg); }}
    .blade.b2 {{ transform: translate(-50%, 0) rotate(120deg); }}
    .blade.b3 {{ transform: translate(-50%, 0) rotate(240deg); }}
    .hub {{
        position: absolute;
        left: 50%;
        top: 50%;
        width: 13px;
        height: 13px;
        transform: translate(-50%, -50%);
        border-radius: 50%;
        background: radial-gradient(circle at 35% 30%, #ffffff, #b7d7cf 55%, #5f7b76);
        box-shadow: 0 0 20px rgba(255,255,255,.55);
    }}
    .mast {{
        position: absolute;
        left: 50%;
        top: 52%;
        width: 5px;
        height: 74px;
        transform: translateX(-50%);
        background: linear-gradient(180deg, rgba(235,255,245,.88), rgba(101,130,105,.36));
        border-radius: 8px;
    }}
    @keyframes spinBlade {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
    }}
    .command-strip {{
        display: flex;
        flex-wrap: wrap;
        gap: .65rem;
        margin: .7rem 0 1rem;
    }}
    .status-pill {{
        padding: .42rem .72rem;
        border-radius: 999px;
        border: 1px solid var(--border);
        color: var(--text);
        background: rgba(255,255,255,.07);
        box-shadow: inset 0 1px 0 rgba(255,255,255,.12);
        font-size: .82rem;
    }}
    .metric-card {{
        padding: 1rem;
        border-radius: 16px;
        border: 1px solid var(--border);
        background: var(--panel);
        box-shadow: 0 14px 40px rgba(0,0,0,.12);
        backdrop-filter: blur(18px);
        min-height: 118px;
        animation: rise .35s ease-out both;
    }}
    .pm-strip {{
        display: grid;
        grid-template-columns: 1.25fr 1fr 1fr 1fr 1.15fr;
        align-items: stretch;
        overflow: hidden;
        border-radius: 10px;
        background: #ffffff;
        border: 1px solid #e0e7df;
        box-shadow: 0 8px 22px rgba(36, 52, 44, .07);
        margin: .75rem 0 1rem;
        min-height: 52px;
    }}
    .pm-strip-item {{
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: .35rem;
        padding: .45rem .65rem;
        color: #24352e;
        font-size: .94rem;
        border-top: 3px solid transparent;
        white-space: nowrap;
    }}
    .pm-strip-item span {{
        font-weight: 500;
    }}
    .pm-strip-item b {{
        font-weight: 900;
    }}
    .pm-strip-item.total {{
        justify-content: flex-start;
        padding-left: 1rem;
        border-top-color: #c7b257;
    }}
    .pm-strip-item.done {{
        border-top-color: #008000;
    }}
    .pm-strip-item.done b {{
        color: #008000;
    }}
    .pm-strip-item.delay {{
        border-top-color: #b38b22;
    }}
    .pm-strip-item.delay b {{
        color: #6b510e;
    }}
    .pm-strip-item.overdue {{
        border-top-color: #8e2727;
    }}
    .pm-strip-item.overdue b {{
        color: #8e2727;
    }}
    .pm-strip-item.due {{
        justify-content: flex-end;
        padding-right: 1rem;
        border-top-color: #8c9398;
    }}
    .pm-strip-item.due b {{
        color: #8c9398;
    }}
    .kpi-3d {{
        position: relative;
        overflow: hidden;
        padding: 1.05rem;
        min-height: 136px;
        border-radius: 20px;
        border: 1px solid var(--border);
        background:
            linear-gradient(145deg, rgba(255,255,255,.14), rgba(255,255,255,.03)),
            var(--panel);
        box-shadow:
            0 26px 70px rgba(0,0,0,.24),
            0 0 34px rgba(56,189,248,.10),
            inset 0 1px 0 rgba(255,255,255,.20);
        transform: perspective(900px) rotateX(4deg) rotateY(-3deg);
        transform-style: preserve-3d;
        transition: transform .25s ease, box-shadow .25s ease;
        animation: floatIn .55s ease-out both;
    }}
    .kpi-3d:hover {{
        transform: perspective(900px) rotateX(0deg) rotateY(0deg) translateY(-4px);
        box-shadow: 0 34px 90px rgba(0,0,0,.32), 0 0 44px rgba(56,189,248,.22);
    }}
    .kpi-3d:before {{
        content: "";
        position: absolute;
        inset: 0;
        background: linear-gradient(120deg, transparent 18%, rgba(255,255,255,.18), transparent 44%);
        transform: translateX(-120%);
        animation: glassSweep 6s ease-in-out infinite;
        pointer-events: none;
    }}
    .kpi-depth {{
        position: absolute;
        right: 14px;
        bottom: -18px;
        font-size: 4.4rem;
        font-weight: 900;
        color: rgba(125,211,252,.08);
        transform: translateZ(-30px);
    }}
    .metric-label {{
        color: var(--muted);
        font-size: .82rem;
        text-transform: uppercase;
        letter-spacing: .08em;
        margin-bottom: .4rem;
    }}
    .metric-value {{
        font-size: 1.75rem;
        font-weight: 800;
        color: var(--text);
        line-height: 1.05;
    }}
    .metric-note {{
        color: var(--muted);
        font-size: .82rem;
        margin-top: .45rem;
    }}
    .metric-delta {{
        color: #7dd3fc;
        font-size: .82rem;
        margin-top: .38rem;
    }}
    .glass-panel {{
        border: 1px solid var(--border);
        background: var(--panel);
        border-radius: 20px;
        padding: 1rem;
        box-shadow: 0 22px 70px rgba(0,0,0,.20), inset 0 1px 0 rgba(255,255,255,.12);
        backdrop-filter: blur(20px);
    }}
    .insight-card {{
        padding: 1rem;
        border-radius: 14px;
        border: 1px solid var(--border);
        background: var(--panel);
        margin-bottom: .75rem;
        backdrop-filter: blur(14px);
    }}
    .alert-high {{ border-left: 4px solid #ef4444; }}
    .alert-mid {{ border-left: 4px solid #f59e0b; }}
    .alert-good {{ border-left: 4px solid #22c55e; }}
    .alert-banner {{
        padding: .85rem 1rem;
        border-radius: 16px;
        border: 1px solid rgba(248,113,113,.34);
        background: linear-gradient(135deg, rgba(239,68,68,.16), rgba(245,158,11,.10));
        box-shadow: 0 14px 40px rgba(0,0,0,.16);
        margin-bottom: .75rem;
    }}
    div[data-testid="stDataFrame"] {{
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid var(--border);
    }}
    .stPlotlyChart {{
        border-radius: 14px;
        border: 1px solid #e3e9e1;
        background: {chart_panel};
        padding: .25rem;
        box-shadow: 0 8px 28px rgba(36,52,44,.07);
    }}
    h1, h2, h3 {{
        color: #17251f;
        letter-spacing: 0;
    }}
    .section-title {{
        margin: .4rem 0 .8rem;
        font-size: 1.2rem;
        font-weight: 800;
        color: var(--text);
    }}
    @keyframes rise {{
        from {{ transform: translateY(8px); opacity: 0; }}
        to {{ transform: translateY(0); opacity: 1; }}
    }}
    @keyframes floatIn {{
        from {{ transform: perspective(900px) rotateX(8deg) rotateY(-8deg) translateY(12px); opacity: 0; }}
        to {{ transform: perspective(900px) rotateX(4deg) rotateY(-3deg) translateY(0); opacity: 1; }}
    }}
    @keyframes glassSweep {{
        0%, 52% {{ transform: translateX(-120%); }}
        72%, 100% {{ transform: translateX(120%); }}
    }}
    @keyframes scanline {{
        0%, 62% {{ transform: translateX(-100%); }}
        82%, 100% {{ transform: translateX(100%); }}
    }}
    @keyframes commandDrift {{
        0%, 100% {{ background-position: 0% 50%, 0 0, 0 0, 0 0; }}
        50% {{ background-position: 100% 50%, 18px 12px, -14px 18px, 0 0; }}
    }}
    @media (max-width: 900px) {{
        .kpi-3d {{ transform: none; }}
        .hero {{ padding: 1rem; }}
        .block-container {{
            padding-left: .85rem;
            padding-right: .85rem;
        }}
        .pm-strip {{
            grid-template-columns: 1fr;
        }}
        .pm-strip-item {{
            justify-content: space-between;
        }}
    }}
    </style>
    """
