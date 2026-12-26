from typing import List, Dict, Any
from utils.distance_utils import calculate_haversine_distance

def generate_mission_summary_html(
    mission: Dict[str, Any],
    waypoints: List[Dict[str, Any]],
    safety_checks: List[Dict[str, Any]],
    theme: str = "Light"
) -> str:
    """
    Generates an HTML snippet summarizing mission parameters, waypoint totals,
    flight metrics, and safety checklist using off-white boxes and black text.
    """
    # Flight metrics
    total_waypoints = len(waypoints)
    total_distance_m = 0.0
    for i in range(total_waypoints - 1):
        total_distance_m += calculate_haversine_distance(
            waypoints[i]["latitude"], waypoints[i]["longitude"],
            waypoints[i + 1]["latitude"], waypoints[i + 1]["longitude"]
        )

    status = mission.get("status", "Needs Revision")
    is_safe = (status == "Safe")
    failed_checks = [c for c in safety_checks if c["result"] != "Pass"]

    # Unified off-white boxes with black text
    outer_bg       = "#F1F3F5"
    outer_border   = "1px solid #CBD5E1"
    outer_shadow   = "0 4px 16px rgba(0, 0, 0, 0.06)"
    title_text     = "#000000"

    metric_bg      = "#F8F9FA"
    metric_border  = "1px solid #D1D5DB"
    metric_accent  = "#0072FF"
    metric_label   = "#000000"
    metric_val     = "#000000"
    metric_shadow  = "0 2px 6px rgba(0, 0, 0, 0.05)"

    th_bg          = "#EFEFEF"
    th_text        = "#000000"
    table_border   = "1px solid #D1D5DB"
    row_pass_bg    = "#FFFFFF"
    row_pass_text  = "#000000"
    row_fail_bg    = "#FEF2F2"
    row_fail_text  = "#000000"

    badge_bg       = "#D1FAE5" if is_safe else "#FEE2E2"
    badge_fg       = "#000000"
    badge_br       = "#10B981" if is_safe else "#EF4444"

    notice_bg      = "#ECFDF5" if is_safe else "#FEF2F2"
    notice_fg      = "#000000"
    notice_br      = "#A7F3D0" if is_safe else "#FCA5A5"

    badge_text = "SAFE" if is_safe else "NEEDS REVISION"
    mission_title = str(mission.get('mission_name', 'UAV Mission Plan'))

    def metric_card(label: str, value: str) -> str:
        return (
            f'<div style="flex:1;min-width:110px;background:{metric_bg};padding:0.85rem 1rem;'
            f'border-radius:10px;border:{metric_border};border-left:4px solid {metric_accent};box-shadow:{metric_shadow};box-sizing:border-box">'
            f'<div style="font-size:0.72rem;color:{metric_label};text-transform:uppercase;letter-spacing:0.06em;font-weight:700;margin-bottom:6px">{label}</div>'
            f'<div style="font-size:1.25rem;font-weight:800;color:{metric_val};letter-spacing:-0.01em">{value}</div>'
            f'</div>'
        )

    metrics_html = (
        metric_card("Altitude", f"{mission.get('altitude')} m") +
        metric_card("Duration", f"{mission.get('duration')} min") +
        metric_card("Waypoints", str(total_waypoints)) +
        metric_card("Path Length", f"{total_distance_m:.0f} m")
    )

    # Safety checklist rows
    checklist_rows = ""
    for check in safety_checks:
        if check["result"] == "Pass":
            icon     = "✅"
            row_bg   = row_pass_bg
            name_col = row_pass_text
            msg_col  = row_pass_text
        else:
            icon     = "❌"
            row_bg   = row_fail_bg
            name_col = row_fail_text
            msg_col  = row_fail_text

        checklist_rows += (
            f'<tr style="background:{row_bg};border-bottom:{table_border}">'
            f'<td style="padding:10px 10px;text-align:center;font-size:0.95rem;width:40px;box-sizing:border-box">{icon}</td>'
            f'<td style="padding:10px 12px;font-weight:700;color:{name_col};font-size:0.85rem;word-break:break-word;box-sizing:border-box">{check["check_name"]}</td>'
            f'<td style="padding:10px 12px;color:{msg_col};font-size:0.85rem;word-break:break-word;box-sizing:border-box">{check["message"]}</td>'
            f'</tr>'
        )

    # Bottom approval notice
    if failed_checks:
        notice_html = (
            f'<div style="margin-top:16px;padding:12px 16px;background:{notice_bg};border:1px solid {notice_br};'
            f'border-radius:8px;color:{notice_fg};font-size:0.85rem;font-weight:600;box-sizing:border-box;width:100%">'
            f'<b>Notice:</b> Mission failed safety constraints and is not approved for flight. '
            f'Review the Suggestions page for recommended corrections.'
            f'</div>'
        )
    else:
        notice_html = (
            f'<div style="margin-top:16px;padding:12px 16px;background:{notice_bg};border:1px solid {notice_br};'
            f'border-radius:8px;color:{notice_fg};font-size:0.85rem;font-weight:600;box-sizing:border-box;width:100%">'
            f'<b>Approved:</b> Mission passed all safety rules and is cleared for execution.'
            f'</div>'
        )

    html = f"""<div style="font-family:'Segoe UI',Roboto,Arial,sans-serif;padding:22px;border-radius:14px;background:{outer_bg};border:{outer_border};margin-top:12px;box-shadow:{outer_shadow};box-sizing:border-box;width:100%;overflow:hidden">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:{table_border};padding-bottom:14px;margin-bottom:18px;box-sizing:border-box;width:100%;gap:12px">
        <div style="font-size:1.15rem;font-weight:800;color:{title_text};letter-spacing:-0.01em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0" title="{mission_title}">{mission_title}</div>
        <span style="padding:6px 14px;border-radius:20px;font-weight:800;font-size:0.75rem;letter-spacing:0.08em;background:{badge_bg};color:{badge_fg};border:1px solid {badge_br};flex-shrink:0;white-space:nowrap">{badge_text}</span>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:14px;margin-bottom:20px;width:100%;box-sizing:border-box">
        {metrics_html}
    </div>
    <div style="font-size:0.8rem;font-weight:800;color:{th_text};text-transform:uppercase;letter-spacing:0.08em;margin-bottom:12px">Rule Compliance Checklist</div>
    <table style="width:100%;table-layout:fixed;border-collapse:separate;border-spacing:0;border-radius:10px;overflow:hidden;border:{table_border};box-sizing:border-box">
        <thead>
            <tr style="background:{th_bg}">
                <th style="padding:10px 10px;text-align:center;font-size:0.78rem;color:{th_text};font-weight:700;width:40px;box-sizing:border-box"></th>
                <th style="padding:10px 12px;text-align:left;font-size:0.78rem;color:{th_text};font-weight:700;width:40%;box-sizing:border-box">Rule</th>
                <th style="padding:10px 12px;text-align:left;font-size:0.78rem;color:{th_text};font-weight:700;width:calc(60% - 40px);box-sizing:border-box">Details</th>
            </tr>
        </thead>
        <tbody>
            {checklist_rows}
        </tbody>
    </table>
    {notice_html}
</div>"""

    return html
