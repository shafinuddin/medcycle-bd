        fig.update_layout(barmode="group", bargap=0.3)
        style_fig(fig, "City Performance", "Units collected vs safely processed (demo)", 380)
        show(fig)
    with c2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=MONTHS_SHORT, y=summary["Processing Rate (%)"], mode="lines+markers+text",
                                 text=[f"{v:.0f}%" for v in summary["Processing Rate (%)"]], textposition="top center",
                                 line=dict(color=EMERALD, width=3, shape="spline"), marker=dict(size=7)))
        style_fig(fig, "Monthly Processing Rate", "Safely processed ÷ collected in month", 380, legend=False)
        fig.update_yaxes(range=[60, 90], ticksuffix="%")
        show(fig)

    html('<div class="card-head" style="margin-top:6px;"><h4>Monthly Summary Report</h4></div>')
    st.dataframe(
        summary, hide_index=True, use_container_width=True,
        column_config={
            "Units Collected": st.column_config.ProgressColumn("Units Collected", format="%d", min_value=0, max_value=1600),
            "Processing Rate (%)": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
    st.download_button("⬇  Download demo report (CSV)", summary.to_csv(index=False).encode("utf-8"),
                       file_name="medcycle_bd_demo_report.csv", mime="text/csv")
    demo_note()


def page_poster() -> None:
    """Compact, single-screen summary designed for a 16:9 poster screenshot."""
    html(f"""
<div class="poster-hero">
<div class="poster-brand">
{logo_svg(82)}
<div>
<h1>MedCycle <span>BD</span></h1>
<div class="tagline">Return Medicines. Protect Lives. Preserve the Environment.</div>
<span class="pb-badge">Medicine Take-Back &amp; Safe Disposal Network · Concept Demo</span>
</div>
</div>
<div class="poster-kpis">
<div class="pk"><i class="fa-solid fa-pills"></i><div class="v">12,850</div><div class="l">Medicines collected (units)</div></div>
<div class="pk"><i class="fa-solid fa-store"></i><div class="v">245</div><div class="l">Pharmacy partners</div></div>
<div class="pk"><i class="fa-solid fa-location-dot"></i><div class="v">38</div><div class="l">Collection centers</div></div>
<div class="pk"><i class="fa-solid fa-shield-halved"></i><div class="v">10,420</div><div class="l">Safely processed (units)</div></div>
</div>
</div>""")
    c1, c2, c3 = st.columns([1.45, 1, 1], gap="small")
    with c1:
        show(fig_monthly_trend(MONTHLY_CAT, height=530, subtitle="Units by category · 12-month demo data"))
    with c2:
        show(fig_category_donut(CAT_TOTALS, height=530))
    with c3:
        show(fig_bd_map(height=530, title="Proposed Center Network", subtitle="5 demo divisions · 38 centers"))
    pipeline(compact=True)
    html("""
<div class="stake">
<span class="s-lab">Connected stakeholders</span>
<span class="chip"><i class="fa-solid fa-house-user"></i>Households</span>
<span class="chip"><i class="fa-solid fa-prescription-bottle-medical"></i>Pharmacies</span>
<span class="chip"><i class="fa-solid fa-hospital"></i>Hospitals</span>
<span class="chip"><i class="fa-solid fa-industry"></i>Pharmaceutical Companies</span>
<span class="chip"><i class="fa-solid fa-location-dot"></i>Collection Centers</span>
<span class="chip"><i class="fa-solid fa-truck"></i>Authorized Disposal Partners</span>
</div>
<div class="poster-foot">Conceptual academic UI demonstration · All figures are fictional sample data · Not a live medical-waste tracking system</div>
""")


PAGES = {
    "Overview": (":material/space_dashboard:", page_overview),
    "Medicine Collection": (":material/medication:", page_collection),
    "Collection Centers": (":material/location_on:", page_centers),
    "Disposal Tracking": (":material/local_shipping:", page_disposal),
    "Pharmacy Partners": (":material/local_pharmacy:", page_partners),
    "Environmental Impact": (":material/eco:", page_impact),
    "Reports & Analytics": (":material/analytics:", page_reports),
    "Poster Preview": (":material/photo_camera:", page_poster),
}

# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "Overview"
# Allow direct links such as ?page=Poster%20Preview (handy for screenshots)
qp = st.query_params.get("page")
if qp in PAGES and st.session_state.get("_qp_applied") != qp:
    st.session_state.page = qp
    st.session_state._qp_applied = qp


def _go(name: str) -> None:
    st.session_state.page = name


with st.sidebar:
    html(f"""
<div class="brand">
{logo_svg(46)}
<div><div class="brand-name">MedCycle <span>BD</span></div>
<div class="brand-tag">Medicine Take-Back Network</div></div>
</div>
<div class="nav-label">Main Menu</div>""")
    for name, (icon, _) in PAGES.items():
        if name == "Poster Preview":
            html('<div class="nav-label" style="margin-top:12px;">Presentation</div>')
        st.button(name, icon=icon, key=f"nav_{name}", use_container_width=True,
                  type="primary" if st.session_state.page == name else "secondary",
                  on_click=_go, args=(name,))
    html("""
<div class="loc-card">
<div class="loc-row"><div class="loc-flag"></div>
<div><div class="loc-title">Bangladesh</div><div class="loc-sub"><i class="fa-solid fa-location-crosshairs"></i> National demo region · 5 divisions</div></div></div>
<div class="loc-cities"><span>Dhaka</span><span>Chattogram</span><span>Sylhet</span><span>Rajshahi</span><span>Khulna</span></div>
</div>
<div class="demo-badge"><i class="fa-solid fa-flask"></i>Conceptual demo · fictional data · not a live network</div>
""")

# ---------------------------------------------------------------------------
# Render selected page
# ---------------------------------------------------------------------------
PAGES[st.session_state.page][1]()
