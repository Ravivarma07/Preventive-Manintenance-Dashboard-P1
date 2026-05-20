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
            radial-gradient(circle at 12% 4%, rgba(222,210,110,.34), transparent 20%),
            radial-gradient(circle at 84% 10%, rgba(61,117,87,.36), transparent 24%),
            linear-gradient(135deg, rgba(7,33,18,.92), rgba(13,22,21,.94) 42%, rgba(79,83,30,.50)),
            repeating-linear-gradient(112deg, rgba(255,255,255,.055) 0 1px, transparent 1px 74px),
            var(--app-bg);
        background-size: 180% 180%, auto, auto, auto, auto;
        animation: commandDrift 18s ease-in-out infinite;
        color: var(--text);
    }}
    [data-testid="stSidebar"] {{
        background: rgba(5, 11, 22, .91);
        border-right: 1px solid var(--border);
        box-shadow: 18px 0 60px rgba(0,0,0,.25);
    }}
    .hero {{
        position: relative;
        overflow: hidden;
        padding: 0;
        min-height: 340px;
        border: 1px solid var(--border);
        background:
            linear-gradient(90deg, rgba(4,12,8,.32), rgba(4,13,8,.08) 46%, rgba(4,12,8,.18)),
            linear-gradient(180deg, rgba(4,9,7,.04), rgba(4,8,7,.55)),
            {hero_image};
        background-size: cover;
        background-position: center;
        border-radius: 22px;
        box-shadow: 0 26px 90px rgba(0,0,0,.25), inset 0 1px 0 rgba(255,255,255,.14);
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
        left: 1.35rem;
        bottom: 1.15rem;
        z-index: 4;
        max-width: 760px;
        padding: .85rem 1rem;
        border-left: 3px solid rgba(213,165,32,.95);
        background: linear-gradient(90deg, rgba(2,8,6,.58), rgba(2,8,6,.20), transparent);
        border-radius: 12px;
    }}
    .hero h1 {{
        margin: 0;
        font-size: clamp(1.7rem, 3vw, 2.65rem);
        letter-spacing: 0;
        text-shadow: 0 4px 24px rgba(0,0,0,.65);
    }}
    .hero p {{
        color: var(--muted);
        margin: .35rem 0 0;
        font-size: 1rem;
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
        width: 114px;
        height: 114px;
    }}
    .turbine-left {{
        left: 22%;
        top: 49%;
        width: 88px;
        height: 88px;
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
        width: 18px;
        height: 18px;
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
        height: 112px;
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
        border-radius: 2px;
        background: #cfe2e2;
        border: 1px solid rgba(36, 52, 44, .30);
        box-shadow: 0 18px 45px rgba(0,0,0,.22);
        margin: .9rem 0 1rem;
        min-height: 44px;
    }}
    .pm-strip-item {{
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: .35rem;
        padding: .45rem .65rem;
        color: #050505;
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
        border-radius: 16px;
        border: 1px solid var(--border);
        background: linear-gradient(145deg, rgba(25,33,31,.82), rgba(12,19,18,.88));
        padding: .35rem;
        box-shadow: 0 20px 56px rgba(0,0,0,.22);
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
        .pm-strip {{
            grid-template-columns: 1fr;
        }}
        .pm-strip-item {{
            justify-content: space-between;
        }}
    }}
    </style>
    """
