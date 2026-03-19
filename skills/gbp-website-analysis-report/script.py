import os
import json
import html as html_lib
from datetime import date

# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------

def safe_html(text: str) -> str:
    return html_lib.escape(str(text or ""), quote=True)


def html_escape(text: str) -> str:
    return html_lib.escape(str(text or ""))


def format_gbp_compare_html(text: str) -> str:
    if not text:
        return ""
    paragraphs = str(text).split("\n")
    return "".join(f"<p>{html_escape(p.strip())}</p>" for p in paragraphs if p.strip())


def _parse_final_summary_to_html(text: str) -> str:
    if not text:
        return "<p>No final assessment provided.</p>"
    paragraphs = str(text).split("\n")
    parts = []
    for p in paragraphs:
        p = p.strip()
        if p:
            parts.append(f"<p style='margin-bottom:12px;'>{html_escape(p)}</p>")
    return "".join(parts) if parts else f"<p>{html_escape(text)}</p>"


# ---------------------------------------------------------------------------
# Report section builders
# ---------------------------------------------------------------------------

def build_task_items(tasks: list) -> str:
    if not tasks:
        return ""
    items = []
    for i, task in enumerate(tasks):
        task_id = f"task_{i}"
        items.append(
            f'<div class="task-item">'
            f'<input type="checkbox" id="{task_id}">'
            f'<label for="{task_id}">{safe_html(str(task))}</label>'
            f'</div>'
        )
    return "\n".join(items)


def build_monitored_rows(keywords: list) -> str:
    if not keywords:
        return "<tr><td>No keywords monitored</td><td>—</td></tr>"
    rows = []
    for kw in keywords:
        keyword = safe_html(str(kw.get("keyword", "")))
        performance = safe_html(str(kw.get("performance", "")))
        rows.append(f"<tr><td>{keyword}</td><td>{performance}</td></tr>")
    return "\n".join(rows)


def build_kw_rows(keywords: list) -> str:
    if not keywords:
        return "<tr><td>No keywords provided</td><td>—</td><td>—</td></tr>"
    rows = []
    for kw in keywords:
        keyword = safe_html(str(kw.get("keyword", "")))
        volume = safe_html(str(kw.get("search_volume", "")))
        difficulty = safe_html(str(kw.get("difficulty", "")))
        rows.append(f"<tr><td>{keyword}</td><td>{volume}</td><td>{difficulty}</td></tr>")
    return "\n".join(rows)


def build_title_rows(client: dict, competitors: list) -> str:
    rows = []
    client_name = safe_html(str(client.get("name", "Client")))
    client_title = safe_html(str(client.get("title", "N/A")))
    client_score = safe_html(str(client.get("title_score", "N/A")))
    rows.append(
        f"<tr>"
        f"<td class='td-bold'>{client_name}</td>"
        f"<td>{client_title}</td>"
        f"<td>{client_score}</td>"
        f"</tr>"
    )
    for comp in (competitors or []):
        comp_name = safe_html(str(comp.get("name", "Competitor")))
        comp_title = safe_html(str(comp.get("title", "N/A")))
        comp_score = safe_html(str(comp.get("title_score", "N/A")))
        rows.append(
            f"<tr>"
            f"<td>{comp_name}</td>"
            f"<td>{comp_title}</td>"
            f"<td>{comp_score}</td>"
            f"</tr>"
        )
    return "\n".join(rows)


def build_comp_cols(competitors: list) -> str:
    cols = []
    for comp in (competitors or []):
        name = safe_html(str(comp.get("name", "Competitor")))
        cols.append(f"<th>{name}</th>")
    return "\n".join(cols)


def build_comp_tds(competitors: list, field: str) -> str:
    tds = []
    for comp in (competitors or []):
        val = safe_html(str(comp.get(field, "N/A")))
        tds.append(f"<td>{val}</td>")
    return "\n".join(tds)


def build_gbp_header_cols(columns: list) -> str:
    cols = []
    for col in (columns or ["ITEM"]):
        col_text = safe_html(str(col))
        cols.append(f"<th>{col_text}</th>")
    return "\n".join(cols)


def build_gbp_rows(columns: list, rows: list) -> str:
    if not rows:
        return "<tr><td>No GBP audit data provided</td></tr>"
    data_cols = columns[1:] if len(columns) > 1 else []
    html_rows = []
    for row in rows:
        item = safe_html(str(row.get("item", "")))
        tds = [f"<td class='td-bold td-nowrap'>{item}</td>"]
        for col in data_cols:
            val = safe_html(str(row.get(col, "N/A")))
            tds.append(f"<td>{val}</td>")
        html_rows.append(f"<tr>{''.join(tds)}</tr>")
    return "\n".join(html_rows)


def get_analysis(analyses: list, idx: int) -> str:
    if analyses and idx < len(analyses):
        return str(analyses[idx])
    return "No analysis provided."


# ---------------------------------------------------------------------------
# HTML template
# ---------------------------------------------------------------------------

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Google Business Profile and Website Analysis Report</title>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{ font-family: 'Manrope', Inter, 'SF Pro Text', 'Helvetica Neue', Arial, sans-serif; background-color: white; min-height: 100vh; }}
    .container {{ max-width: 420mm; margin: 0 auto; background-color: white; padding: 48px; }}
    h1 {{ font-size: 1.875rem; color: #155DFC; font-weight: 700; margin-bottom: 16px; }}
    h2 {{ font-size: 1.5rem; color: #155DFC; font-weight: 600; margin-bottom: 16px; }}
    h3 {{ font-size: 1.25rem; color: #155DFC; font-weight: 600; margin-bottom: 16px; }}
    h4 {{ font-size: 1.125rem; color: #155DFC; font-weight: 600; margin-bottom: 12px; }}
    p {{ font-size: 1rem; font-weight: 400; line-height: 1.5; }}
    .font-medium {{ font-weight: 500; }}
    .font-semibold {{ font-weight: 600; }}
    .mb-3 {{ margin-bottom: 12px; }}
    .mb-4 {{ margin-bottom: 16px; }}
    .mt-4 {{ margin-top: 16px; }}
    .mb-6 {{ margin-bottom: 24px; }}
    .gbp-compare-summary p {{ margin-bottom: 12px; }}
    .gbp-compare-summary p:last-child {{ margin-bottom: 0; }}
    .mb-8 {{ margin-bottom: 32px; }}
    .pb-6 {{ padding-bottom: 24px; }}
    .header {{ margin-bottom: 32px; padding-bottom: 24px; border-bottom: 2px solid #DBEAFE; }}
    .section {{ margin-bottom: 32px; }}
    .page-break {{ page-break-before: always; }}
    .task-list {{ display: flex; flex-direction: column; gap: 12px; }}
    .task-item {{ display: flex; align-items: center; gap: 12px; }}
    .task-item input[type="checkbox"] {{ width: 20px; height: 20px; border: 2px solid #DBEAFE; border-radius: 4px; cursor: pointer; accent-color: #155DFC; }}
    .task-item label {{ font-size: 1rem; font-weight: 400; cursor: pointer; }}
    table {{ width: 100%; border-collapse: collapse; border: 1px solid #DBEAFE; margin-bottom: 24px; }}
    thead {{ background-color: #EFF6FF; }}
    th {{ text-align: left; padding: 16px; font-size: 1rem; font-weight: 600; border: 1px solid #DBEAFE; }}
    td {{ padding: 16px; font-size: 1rem; font-weight: 400; border: 1px solid #DBEAFE; }}
    .table-small th, .table-small td {{ padding: 12px; }}
    table.gbp-audit-table {{ table-layout: fixed; }}
    table.gbp-audit-table th:first-child, table.gbp-audit-table td:first-child {{ width: 10%; }}
    table.gbp-audit-table th:not(:first-child), table.gbp-audit-table td:not(:first-child) {{ width: calc(90% / 6); word-wrap: break-word; overflow-wrap: break-word; }}
    .td-bold {{ font-weight: 600; }}
    .td-medium {{ font-weight: 500; }}
    .td-nowrap {{ white-space: nowrap; }}
    .overflow-x-auto {{ overflow-x: auto; }}
    .summary-box {{ background-color: #EFF6FF; border: 1px solid #DBEAFE; border-radius: 8px; padding: 24px; margin-bottom: 24px; }}
    ul {{ list-style-type: disc; margin-left: 24px; margin-bottom: 24px; }}
    ul li {{ margin-bottom: 8px; }}
    .footer {{ margin-top: 48px; padding-top: 24px; border-top: 2px solid #DBEAFE; text-align: center; }}
    .footer a {{ color: #155DFC; text-decoration: none; font-weight: 600; }}
    .footer a:hover {{ text-decoration: underline; }}
    @media print {{
      @page {{ size: landscape; }}
      .page-break {{ page-break-before: always; }}
      body {{ background-color: white; }}
      .container {{ max-width: 100%; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>Google Business Profile and Website Analysis Report for {biz_name_safe}</h1>
      <p class="mb-4">
        The following is an analysis of your Website and Google Business Profile optimization. This allows us to identify which elements are optimized and which need improvement.
      </p>
      <p class="font-medium"><span>Analysis Date:</span> {analysis_date_safe}</p>
    </div>

    <div class="section">
      <h2 class="mb-6">Immediate actionable task for {biz_name_safe} to implement</h2>
      <div class="task-list">
        {task_items_html}
      </div>
    </div>

    <div class="section">
      <h2>Jumper Media Current Report</h2>
      <p class="mb-6">
        This is your current ranking performance in Jumper Media (0%–100%). 100% Performance means your Google Business Profile ranks in the top 3 in all the areas we're targeting.
      </p>
      <div class="overflow-x-auto">
        <table>
          <thead><tr><th>Monitored Keyword</th><th>Performance</th></tr></thead>
          <tbody>{monitored_rows_html}</tbody>
        </table>
      </div>
      <p class="mb-8"><span class="font-semibold">Summary:</span> {jumper_summary_safe}</p>
    </div>

    <div class="section page-break">
      <h2>Keyword Research</h2>
      <p class="mb-6">These are keywords with their search volume that can be valuable for your business.</p>
      <div class="overflow-x-auto">
        <table>
          <thead><tr><th>Keyword</th><th>Search Volume</th><th>Difficulty</th></tr></thead>
          <tbody>{kw_rows_html}</tbody>
        </table>
      </div>
    </div>

    <div class="section page-break">
      <h2>Website Audit</h2>
      <p class="mb-6">
        Your website is an important part of your online presence and it's closely related to how your Google Business Profile ranks in your local area.
      </p>

      <h3>Title Analysis</h3>
      <p class="mb-6">
        The title is one of the most important SEO signals. Below you can see how you compare with your competitors. Note, we recommend your H1 tag to be the same or very similar to your Title.
      </p>
      <div class="overflow-x-auto">
        <table>
          <thead><tr><th>Business</th><th>Title</th><th>Score</th></tr></thead>
          <tbody>{title_rows_html}</tbody>
        </table>
      </div>
      <p class="mb-8"><span class="font-semibold">Summary:</span> {title_summary_safe}</p>

      <h3>Main Website SEO Scorecard</h3>
      <p class="mb-6">
        This scorecard is for the page linked from your Google Business Profile comparing it with the top competitors ranking in your area.
      </p>
      <div class="overflow-x-auto">
        <table class="table-small">
          <thead>
            <tr>
              <th>ITEM</th>
              <th>{biz_name_safe}</th>
              {comp_cols_html}
              <th>Analysis</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td class="td-bold td-nowrap">Page Sections (H Tag Structure)</td>
              <td>{client_h}</td>
              {comp_tds_h}
              <td>{analysis_0}</td>
            </tr>
            <tr>
              <td class="td-bold td-nowrap">Keyword Optimization</td>
              <td>{client_kw}</td>
              {comp_tds_kw}
              <td>{analysis_1}</td>
            </tr>
            <tr>
              <td class="td-bold td-nowrap">Content Length</td>
              <td>{client_words}</td>
              {comp_tds_words}
              <td>{analysis_2}</td>
            </tr>
            <tr>
              <td class="td-bold td-nowrap">Media Elements</td>
              <td>{client_imgs}</td>
              {comp_tds_imgs}
              <td>{analysis_3}</td>
            </tr>
            <tr>
              <td class="td-bold td-nowrap">Internal Linking</td>
              <td>{client_links}</td>
              {comp_tds_links}
              <td>{analysis_4}</td>
            </tr>
            <tr>
              <td class="td-bold td-nowrap">Embedded GBP</td>
              <td>{client_gbp}</td>
              {comp_tds_gbp}
              <td>{analysis_5}</td>
            </tr>
            <tr>
              <td class="td-bold td-nowrap">Domain Rating</td>
              <td>{client_dr}</td>
              {comp_tds_dr}
              <td>{analysis_6}</td>
            </tr>
            <tr>
              <td class="td-bold td-nowrap">Domain Age</td>
              <td>{client_age}</td>
              {comp_tds_age}
              <td>{analysis_7}</td>
            </tr>
            <tr>
              <td class="td-bold td-nowrap">Backlinks Count</td>
              <td>{client_bl}</td>
              {comp_tds_bl}
              <td>{analysis_8}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="summary-box">
        <h4>Summary and Suggestions:</h4>
        <p>{seo_suggestions_safe}</p>
      </div>
    </div>

    <div class="section page-break">
      <h2>Google Business Profile Audit</h2>
      <p class="mb-6">
        In this section, we analyze your Google Business Profile to find what areas are optimized and which ones need improvement compared to the top-ranking competitors in your area.
      </p>
      <div class="overflow-x-auto">
        <table class="table-small gbp-audit-table">
          <thead><tr>{gbp_header_cols_html}</tr></thead>
          <tbody>{gbp_rows_html}</tbody>
        </table>
      </div>
      <div class="summary-box mb-6">
        <h4>How you compare:</h4>
        <div class="gbp-compare-summary">{gbp_compare_html}</div>
      </div>
    </div>

    <div class="section">
      <h2>Final Assessment:</h2>
      <div class="summary-box">
        {final_summary_html}
      </div>
    </div>

    <div class="footer">
      <p>Powered by <a href="https://oya.ai" target="_blank">oya.ai</a></p>
    </div>
  </div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Report generator
# ---------------------------------------------------------------------------

def do_generate_report(inp: dict) -> dict:
    biz_name = str(inp.get("biz_name", "")).strip()
    if not biz_name:
        return {"error": "Provide biz_name (the client's business name)"}

    analysis_date = str(inp.get("analysis_date", "") or date.today().strftime("%B %d, %Y"))
    immediate_tasks = inp.get("immediate_tasks", []) or []
    monitored_keywords = inp.get("monitored_keywords", []) or []
    jumper_summary = str(inp.get("jumper_summary", "") or "")
    keyword_research = inp.get("keyword_research", []) or []
    website_audit = inp.get("website_audit", {}) or {}
    gbp_audit = inp.get("gbp_audit", {}) or {}
    final_summary = str(inp.get("final_summary", "") or "")

    # Website audit fields
    client = website_audit.get("client", {}) or {}
    competitors = website_audit.get("competitors", []) or []
    title_summary = str(website_audit.get("title_summary", "") or "")
    analyses = website_audit.get("analyses", []) or []
    seo_suggestions = str(website_audit.get("seo_suggestions", "") or "")

    # GBP audit fields
    gbp_columns = gbp_audit.get("columns", ["ITEM"]) or ["ITEM"]
    gbp_rows_data = gbp_audit.get("rows", []) or []
    gbp_compare_summary = str(gbp_audit.get("compare_summary", "") or "")

    # Build task items
    task_items_html = build_task_items(immediate_tasks)
    if not task_items_html:
        task_items_html = (
            '<div class="task-item">'
            '<input type="checkbox" id="task_none">'
            '<label for="task_none">No immediate tasks identified</label>'
            '</div>'
        )

    html_content = HTML_TEMPLATE.format(
        biz_name_safe=safe_html(biz_name),
        analysis_date_safe=safe_html(analysis_date),
        task_items_html=task_items_html,
        monitored_rows_html=build_monitored_rows(monitored_keywords),
        jumper_summary_safe=html_escape(jumper_summary),
        kw_rows_html=build_kw_rows(keyword_research),
        title_rows_html=build_title_rows(client, competitors),
        title_summary_safe=html_escape(title_summary),
        comp_cols_html=build_comp_cols(competitors),
        client_h=safe_html(str(client.get("h_tags", "N/A"))),
        comp_tds_h=build_comp_tds(competitors, "h_tags"),
        analysis_0=html_escape(get_analysis(analyses, 0)),
        client_kw=safe_html(str(client.get("keyword_opt", "N/A"))),
        comp_tds_kw=build_comp_tds(competitors, "keyword_opt"),
        analysis_1=html_escape(get_analysis(analyses, 1)),
        client_words=safe_html(str(client.get("word_count", "N/A"))),
        comp_tds_words=build_comp_tds(competitors, "word_count"),
        analysis_2=html_escape(get_analysis(analyses, 2)),
        client_imgs=safe_html(str(client.get("images", "N/A"))),
        comp_tds_imgs=build_comp_tds(competitors, "images"),
        analysis_3=html_escape(get_analysis(analyses, 3)),
        client_links=safe_html(str(client.get("internal_links", "N/A"))),
        comp_tds_links=build_comp_tds(competitors, "internal_links"),
        analysis_4=html_escape(get_analysis(analyses, 4)),
        client_gbp=safe_html(str(client.get("gbp_embedded", "N/A"))),
        comp_tds_gbp=build_comp_tds(competitors, "gbp_embedded"),
        analysis_5=html_escape(get_analysis(analyses, 5)),
        client_dr=safe_html(str(client.get("domain_rating", "N/A"))),
        comp_tds_dr=build_comp_tds(competitors, "domain_rating"),
        analysis_6=html_escape(get_analysis(analyses, 6)),
        client_age=safe_html(str(client.get("domain_age", "N/A"))),
        comp_tds_age=build_comp_tds(competitors, "domain_age"),
        analysis_7=html_escape(get_analysis(analyses, 7)),
        client_bl=safe_html(str(client.get("backlinks", "N/A"))),
        comp_tds_bl=build_comp_tds(competitors, "backlinks"),
        analysis_8=html_escape(get_analysis(analyses, 8)),
        seo_suggestions_safe=html_escape(seo_suggestions),
        gbp_header_cols_html=build_gbp_header_cols(gbp_columns),
        gbp_rows_html=build_gbp_rows(gbp_columns, gbp_rows_data),
        gbp_compare_html=format_gbp_compare_html(gbp_compare_summary),
        final_summary_html=_parse_final_summary_to_html(final_summary),
    )

    # Write file
    safe_name = "".join(c if c.isalnum() or c in "._- " else "_" for c in biz_name).strip()
    safe_name = safe_name.replace(" ", "_")[:60] or "business"
    filename = f"gbp_website_analysis_{safe_name}.html"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)

    return filename, {
        "status": "ok",
        "filename": filename,
        "biz_name": biz_name,
        "analysis_date": analysis_date,
        "competitors_count": len(competitors),
        "keywords_count": len(keyword_research),
        "tasks_count": len(immediate_tasks),
        "message": f"Report generated successfully for {biz_name}",
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

try:
    inp = json.loads(os.environ.get("INPUT_JSON", "{}"))
    action = inp.get("action", "generate_report")

    if action == "generate_report":
        result = do_generate_report(inp)
        if isinstance(result, tuple):
            filepath, data = result
            print(f"A2ABASEAI_FILE: {filepath}")
            print(json.dumps(data))
        else:
            print(json.dumps(result))
    else:
        print(json.dumps({"error": f"Unknown action: '{action}'. Available: generate_report"}))

except Exception as e:
    print(json.dumps({"error": str(e)}))