"""
Weekly Consolidated Email Notifier Agent:
Runs every Monday (after the News Radar, US Subnational Agent, and Profile Updater)
and sends a single consolidated Portuguese report to the configured email address
(default: androidvx@gmail.com) reporting BOTH:
  1) News Radar Global + Profile Update Proposals (updates found OR none found)
  2) US Subnational Regulatory Monitor (trackers CTFK/ANRF/Truth/PHLC, new
     municipalities, litigation, local/state news — found OR none found)

Supports SMTP TLS (e.g., Gmail App Password via SMTP_PASSWORD) or Resend API
(RESEND_API_KEY). Always saves agents/output/weekly_digest_latest.{md,html}.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import os
import re
import smtplib
import ssl
from datetime import datetime, timedelta, timezone
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parent.parent
NEWS_PATH = ROOT / "web" / "data" / "news_updates.json"
PROPOSALS_PATH = ROOT / "agents" / "output" / "profile_update_proposals.json"
US_LATEST_PATH = ROOT / "agents" / "output" / "us_subnational_latest.json"
DIGEST_STATE_PATH = ROOT / "agents" / "output" / "email_digest_state.json"
DIGEST_MD_PATH = ROOT / "agents" / "output" / "weekly_digest_latest.md"
DIGEST_HTML_PATH = ROOT / "agents" / "output" / "weekly_digest_latest.html"

DEFAULT_EMAIL = "androidvx@gmail.com"
OBSERVATORY_URL = "https://androidvx.github.io/tobacco-additives-observatory/"

STAGE_PT = {
    "enacted_in_force": "Promulgada / em vigor",
    "enacted_pending": "Promulgada (vigência futura)",
    "proposed_bill": "Projeto / proposta",
    "litigation_challenge": "Litígio / judicialização",
    "reversed_repealed": "Revogada / retirada",
    "enforcement_update": "Fiscalização / atualização",
}


def _load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def build_digest(window_days: int = 7) -> dict[str, Any]:
    now_utc = datetime.now(timezone.utc)
    now_iso = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    today_br = now_utc.strftime("%d/%m/%Y")
    since_date = (now_utc - timedelta(days=window_days)).strftime("%Y-%m-%d")

    news_data = _load_json(NEWS_PATH, {}) or {}
    proposals_data = _load_json(PROPOSALS_PATH, {}) or {}
    us_data = _load_json(US_LATEST_PATH, {}) or {}
    prev_state = _load_json(DIGEST_STATE_PATH, {}) or {}

    seen_news_urls = set(prev_state.get("emailed_news_urls", []))
    all_articles = news_data.get("articles", [])

    # New radar items: published in the window AND not already emailed in a prior weekly digest
    new_news_articles = [
        a for a in all_articles
        if (a.get("published_date") or "") >= since_date and a.get("url") not in seen_news_urls
    ]
    new_news_articles.sort(
        key=lambda a: (a.get("published_date") or "", a.get("relevance_score") or 0),
        reverse=True,
    )

    proposals_count = int((proposals_data.get("metadata") or {}).get("proposals_count") or 0)
    watchlist_count = len(news_data.get("watchlist", []))
    news_has_updates = bool(new_news_articles)

    # US Subnational findings
    us_trackers = us_data.get("tracker_checks", [])
    us_new_locs = us_data.get("new_localities_detected", [])
    us_new_lit = us_data.get("new_litigation_items", [])
    us_new_ord = us_data.get("new_ordinance_items", [])
    us_has_updates = bool(us_data.get("has_updates"))
    us_baseline = us_data.get("baseline_entries_count", 453)

    any_updates = news_has_updates or us_has_updates
    status_tag = "Atualizações encontradas" if any_updates else "Sem novas atualizações"
    subject = f"[Observatório Aditivos] Relatório Semanal ({today_br}) — {status_tag}"

    return {
        "generated_at_utc": now_iso,
        "today_br": today_br,
        "since_date": since_date,
        "window_days": window_days,
        "subject": subject,
        "any_updates": any_updates,
        "news": {
            "has_updates": news_has_updates,
            "new_articles": new_news_articles,
            "total_catalog": (news_data.get("metadata") or {}).get("total_items", len(all_articles)),
            "watchlist_count": watchlist_count,
            "proposals_count": proposals_count,
            "radar_generated_at": (news_data.get("metadata") or {}).get("generated_at_utc", "n/d"),
        },
        "us_subnational": {
            "has_updates": us_has_updates,
            "generated_at": us_data.get("generated_at_utc", "n/d"),
            "baseline_count": us_baseline,
            "trackers": us_trackers,
            "new_localities": us_new_locs,
            "new_litigation": us_new_lit,
            "new_ordinances": us_new_ord,
            "total_scanned_news": us_data.get("total_scanned_news", 0),
        },
    }


def render_markdown(digest: dict[str, Any]) -> str:
    n = digest["news"]
    u = digest["us_subnational"]
    lines = [
        f"# Relatório Semanal do Observatório de Aditivos ({digest['today_br']})",
        "",
        f"- **Janela analisada:** últimos {digest['window_days']} dias (desde `{digest['since_date']}`)",
        f"- **Status geral:** {'**Novas atualizações encontradas**' if digest['any_updates'] else 'Nenhuma nova atualização identificada pelos agentes neste período'}",
        f"- **Observatório online:** {OBSERVATORY_URL}",
        "",
        "---",
        "",
        "## 1. Agentes de Notícias (Radar Regulatório Global em 20 Idiomas)",
        f"- **Execução do Radar:** `{n['radar_generated_at']}` · Base acumulada: `{n['total_catalog']}` alertas · Watchlist: `{n['watchlist_count']}` jurisdições · Propostas abertas para Diretório/Gavetas: `{n['proposals_count']}`",
        "",
    ]

    if n["has_updates"]:
        lines.append(f"Foram identificadas **{len(n['new_articles'])}** novas notícias/sinais regulatórios desde `{digest['since_date']}`:")
        lines.append("")
        for a in n["new_articles"][:25]:
            c_pt = a.get("country_name_pt") or a.get("country_iso3") or "Global"
            stage_pt = STAGE_PT.get(a.get("regulatory_stage", ""), a.get("regulatory_stage", ""))
            title = a.get("title_en") or a.get("title_original") or "(sem título)"
            lines.append(
                f"- `{a.get('published_date', '')}` · **{c_pt}** ({stage_pt}): {title} — *{a.get('source', '')}* ([fonte]({a.get('url', '')}))"
            )
        if len(n["new_articles"]) > 25:
            lines.append(f"- ... e mais {len(n['new_articles']) - 25} alertas listados na aba Radar Regulatório.")
    else:
        lines.append("**Nenhuma nova atualização regulatória identificada pelos agentes de notícias neste período.**")

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Agente Subnacional dos EUA",
            f"- **Execução do Agente EUA:** `{u['generated_at']}` · Base local consolidada: `{u['baseline_count']}` registros",
            "",
            "### Bases oficiais monitoradas",
            "| Fonte | Status | Edição / Resumo | Situação |",
            "| :--- | :--- | :--- | :--- |",
        ]
    )
    if u["trackers"]:
        for tc in u["trackers"]:
            st_lbl = "**ATUALIZADO**" if tc.get("changed") else "Sem alteração"
            lines.append(f"| {tc.get('name', tc.get('id'))} | `{tc.get('status', 'n/d')}` | {tc.get('summary', '')} | {st_lbl} |")
    else:
        lines.append("| — | — | Relatório do agente subnacional ainda não executado neste ambiente | — |")

    lines.append("")
    if u["new_localities"]:
        lines.append(f"### Novos municípios/condados detectados ({len(u['new_localities'])})")
        for loc in u["new_localities"]:
            lines.append(f"- **{loc['municipality']}, {loc['state']}** ({loc.get('source', '')})")
        lines.append("")

    if u["new_litigation"]:
        lines.append(f"### Novas notícias sobre litígios subnacionais ({len(u['new_litigation'])})")
        for it in u["new_litigation"][:15]:
            lines.append(f"- `{it['published_date']}` — {it['title']} (*{it['source']}*) — [link]({it['url']})")
        lines.append("")

    if u["new_ordinances"]:
        lines.append(f"### Novas notícias sobre leis estaduais/municipais nos EUA ({len(u['new_ordinances'])})")
        for it in u["new_ordinances"][:15]:
            lines.append(f"- `{it['published_date']}` — {it['title']} (*{it['source']}*) — [link]({it['url']})")
        lines.append("")

    if not u["has_updates"]:
        lines.append("**Nenhuma nova atualização subnacional dos EUA identificada neste período.**")

    return "\n".join(lines).strip() + "\n"


def render_html(digest: dict[str, Any]) -> str:
    esc = html_lib.escape
    n = digest["news"]
    u = digest["us_subnational"]

    overall_bg = "#ecfeff" if digest["any_updates"] else "#f8fafc"
    overall_border = "#0284c7" if digest["any_updates"] else "#cbd5e1"
    overall_txt = (
        "Novas atualizações regulatórias identificadas nesta semana"
        if digest["any_updates"]
        else "Sem novas atualizações — todos os monitores executados normalmente"
    )

    if n["has_updates"]:
        news_items_html = "".join(
            f"""<li style="margin-bottom:8px;">
                <span style="color:#475569;font-size:12px;">{esc(a.get('published_date', ''))}</span> ·
                <strong>{esc(a.get('country_name_pt') or a.get('country_iso3') or 'Global')}</strong>
                <span style="background:#e0f2fe;color:#0369a1;padding:1px 6px;border-radius:4px;font-size:11px;">{esc(STAGE_PT.get(a.get('regulatory_stage', ''), a.get('regulatory_stage', '')))}</span><br/>
                {esc(a.get('title_en') or a.get('title_original') or '')}
                <span style="color:#64748b;font-size:12px;">({esc(a.get('source', ''))})</span>
                — <a href="{esc(a.get('url', ''))}" style="color:#0284c7;">fonte</a>
            </li>"""
            for a in n["new_articles"][:25]
        )
        news_body_html = f'<p style="margin:0 0 10px;"><strong>{len(n["new_articles"])}</strong> novas notícias/sinais encontrados desde {esc(digest["since_date"])}:</p><ul style="padding-left:18px;margin:0;">{news_items_html}</ul>'
    else:
        news_body_html = (
            '<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:10px 12px;color:#334155;">'
            "Nenhuma nova atualização regulatória identificada pelos agentes de notícias neste período."
            "</div>"
        )

    tracker_rows_html = ""
    for tc in u["trackers"]:
        badge = (
            '<span style="background:#fef3c7;color:#92400e;padding:2px 7px;border-radius:999px;font-size:11px;font-weight:700;">ATUALIZADO</span>'
            if tc.get("changed")
            else '<span style="background:#e2e8f0;color:#334155;padding:2px 7px;border-radius:999px;font-size:11px;">Sem alteração</span>'
        )
        tracker_rows_html += (
            f'<tr>'
            f'<td style="padding:6px 8px;border-bottom:1px solid #e2e8f0;"><a href="{esc(tc.get("url", ""))}" style="color:#0f2942;font-weight:600;text-decoration:none;">{esc(tc.get("name", ""))}</a></td>'
            f'<td style="padding:6px 8px;border-bottom:1px solid #e2e8f0;font-size:12px;">{esc(tc.get("summary", ""))}</td>'
            f'<td style="padding:6px 8px;border-bottom:1px solid #e2e8f0;">{badge}</td>'
            f"</tr>"
        )

    us_details = ""
    if u["new_localities"]:
        locs_li = "".join(f"<li><strong>{esc(l['municipality'])}, {esc(l['state'])}</strong> ({esc(l.get('source', ''))})</li>" for l in u["new_localities"])
        us_details += f'<h4 style="margin:12px 0 6px;color:#0f2942;">Novos municípios/condados detectados ({len(u["new_localities"])})</h4><ul style="padding-left:18px;margin:0;">{locs_li}</ul>'
    if u["new_litigation"]:
        lit_li = "".join(
            f'<li style="margin-bottom:6px;"><span style="color:#475569;font-size:12px;">{esc(it["published_date"])}</span> — {esc(it["title"])} ({esc(it["source"])}) — <a href="{esc(it["url"])}" style="color:#0284c7;">link</a></li>'
            for it in u["new_litigation"][:15]
        )
        us_details += f'<h4 style="margin:12px 0 6px;color:#0f2942;">Novas notícias de litígios subnacionais ({len(u["new_litigation"])})</h4><ul style="padding-left:18px;margin:0;">{lit_li}</ul>'
    if u["new_ordinances"]:
        ord_li = "".join(
            f'<li style="margin-bottom:6px;"><span style="color:#475569;font-size:12px;">{esc(it["published_date"])}</span> — {esc(it["title"])} ({esc(it["source"])}) — <a href="{esc(it["url"])}" style="color:#0284c7;">link</a></li>'
            for it in u["new_ordinances"][:15]
        )
        us_details += f'<h4 style="margin:12px 0 6px;color:#0f2942;">Novas normas estaduais/municipais nos EUA ({len(u["new_ordinances"])})</h4><ul style="padding-left:18px;margin:0;">{ord_li}</ul>'
    if not u["has_updates"]:
        us_details += (
            '<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:10px 12px;color:#334155;margin-top:10px;">'
            "Nenhuma nova atualização subnacional dos EUA identificada neste período."
            "</div>"
        )

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8" /></head>
<body style="font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f1f5f9;margin:0;padding:20px;color:#1e293b;">
  <div style="max-width:680px;margin:0 auto;background:#ffffff;border-radius:12px;border:1px solid #cbd5e1;overflow:hidden;">
    <div style="background:#0f2942;color:#ffffff;padding:18px 22px;">
      <div style="font-size:12px;opacity:0.85;text-transform:uppercase;letter-spacing:0.05em;">Monitoramento Automático das Segundas-feiras</div>
      <h2 style="margin:4px 0 0;font-size:19px;">Observatório Global de Aditivos em Produtos de Tabaco e de Nicotina</h2>
      <div style="font-size:13px;margin-top:4px;opacity:0.9;">Relatório semanal de {esc(digest['today_br'])}</div>
    </div>

    <div style="padding:18px 22px;">
      <div style="background:{overall_bg};border:1px solid {overall_border};border-radius:8px;padding:11px 14px;margin-bottom:18px;">
        <strong>Status geral:</strong> {esc(overall_txt)}<br/>
        <span style="font-size:12px;color:#475569;">Site público: <a href="{OBSERVATORY_URL}" style="color:#0284c7;">{OBSERVATORY_URL}</a></span>
      </div>

      <h3 style="margin:0 0 6px;color:#0f2942;border-bottom:2px solid #e2e8f0;padding-bottom:4px;">1. Agentes de Notícias (Radar Regulatório Global)</h3>
      <p style="font-size:12px;color:#475569;margin:0 0 10px;">
        Base acumulada: <strong>{n['total_catalog']}</strong> alertas · Watchlist: <strong>{n['watchlist_count']}</strong> países · Propostas abertas (Diretório/Gavetas): <strong>{n['proposals_count']}</strong>
      </p>
      {news_body_html}

      <h3 style="margin:22px 0 6px;color:#0f2942;border-bottom:2px solid #e2e8f0;padding-bottom:4px;">2. Agente Subnacional dos EUA</h3>
      <p style="font-size:12px;color:#475569;margin:0 0 10px;">
        Registros estaduais/municipais/tribais consolidados em <code>us_local.json</code>: <strong>{u['baseline_count']}</strong>
      </p>
      <table style="width:100%;border-collapse:collapse;font-size:13px;border:1px solid #e2e8f0;">
        <thead>
          <tr style="background:#f8fafc;text-align:left;">
            <th style="padding:6px 8px;border-bottom:1px solid #cbd5e1;">Fonte Oficial</th>
            <th style="padding:6px 8px;border-bottom:1px solid #cbd5e1;">Situação / Edição</th>
            <th style="padding:6px 8px;border-bottom:1px solid #cbd5e1;">Status</th>
          </tr>
        </thead>
        <tbody>{tracker_rows_html}</tbody>
      </table>
      {us_details}
    </div>

    <div style="background:#f8fafc;border-top:1px solid #e2e8f0;padding:12px 22px;font-size:11px;color:#64748b;">
      Enviado automaticamente toda segunda-feira pelo pipeline GitHub Actions (Radar 06:00 UTC · Subnacional EUA 06:15 UTC · Perfis 06:30 UTC · E-mail 06:45 UTC).
    </div>
  </div>
</body>
</html>
"""


def _send_via_smtp(
    smtp_host: str,
    port: int,
    smtp_user: str,
    smtp_password: str,
    msg: MIMEMultipart,
) -> None:
    ctx = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(
            smtp_host, port, local_hostname="localhost", timeout=25, context=ctx
        ) as server:
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(
            smtp_host, port, local_hostname="localhost", timeout=25
        ) as server:
            server.ehlo()
            server.starttls(context=ctx)
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)


def send_email(to_email: str, subject: str, md_body: str, html_body: str) -> str:
    """Send consolidated report via Resend HTTPS API (preferred) or SMTP SSL/TLS."""
    resend_key = os.environ.get("RESEND_API_KEY", "").strip()
    if resend_key:
        from_addr = os.environ.get(
            "RESEND_FROM", "Observatório Aditivos <onboarding@resend.dev>"
        ).strip()
        resp = requests.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {resend_key}",
                "Content-Type": "application/json",
            },
            json={
                "from": from_addr,
                "to": [to_email],
                "subject": subject,
                "text": md_body,
                "html": html_body,
            },
            timeout=20,
        )
        if not resp.ok:
            print(f"[EmailNotifier] Resend API error {resp.status_code}: {resp.text[:300]}")
            resp.raise_for_status()
        return "resend_api"

    smtp_password = re.sub(r"\s+", "", os.environ.get("SMTP_PASSWORD", ""))
    smtp_user = (os.environ.get("SMTP_USER") or to_email).strip()
    smtp_host = (os.environ.get("SMTP_HOST") or "smtp.gmail.com").strip()
    primary_port = int(os.environ.get("SMTP_PORT") or "465")

    if smtp_password:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = Header(subject, "utf-8")
        msg["From"] = formataddr((str(Header("Observatório Aditivos", "utf-8")), smtp_user))
        msg["To"] = to_email
        msg.attach(MIMEText(md_body, "plain", "utf-8"))
        msg.attach(MIMEText(html_body, "html", "utf-8"))

        ports_to_try = [primary_port]
        if primary_port == 465:
            ports_to_try.append(587)
        elif primary_port == 587:
            ports_to_try.append(465)

        last_exc: Exception | None = None
        for port in ports_to_try:
            print(
                f"[EmailNotifier] Trying SMTP {smtp_host}:{port} as {smtp_user} "
                f"(secret_len={len(smtp_password)})"
            )
            try:
                _send_via_smtp(smtp_host, port, smtp_user, smtp_password, msg)
                return f"smtp:{smtp_host}:{port}"
            except smtplib.SMTPAuthenticationError as exc:
                print(
                    f"[EmailNotifier] SMTP authentication failed ({exc.smtp_code}): "
                    "Verify SMTP_PASSWORD is a 16-character Gmail App Password for "
                    f"{smtp_user}."
                )
                raise
            except (smtplib.SMTPServerDisconnected, OSError, smtplib.SMTPConnectError) as exc:
                print(f"[EmailNotifier] Port {port} failed ({type(exc).__name__}: {exc})")
                last_exc = exc
            except Exception as exc:
                print(f"[EmailNotifier] SMTP error on port {port}: {type(exc).__name__}: {exc}")
                raise
        if last_exc:
            print(
                "[EmailNotifier] Hint: Google frequently drops SMTP AUTH from GitHub Actions cloud IPs. "
                "Add RESEND_API_KEY in GitHub Secrets for reliable HTTPS email delivery."
            )
            raise last_exc

    return "none_configured"


def main() -> None:
    parser = argparse.ArgumentParser(description="Send weekly Observatory update email digest")
    parser.add_argument("--to", default="", help="Recipient email address")
    parser.add_argument("--window-days", type=int, default=7, help="Lookback window in days")
    parser.add_argument("--dry-run", action="store_true", help="Generate report files without sending email or updating state")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if no email secret is configured")
    parser.add_argument(
        "--skip-if-recent-days",
        type=int,
        default=0,
        help="Skip sending if a digest was already sent within the last N days",
    )
    args = parser.parse_args()

    if args.skip_if_recent_days > 0 and not args.dry_run:
        prev_state = _load_json(DIGEST_STATE_PATH, {}) or {}
        last_sent_raw = (prev_state.get("last_sent_utc") or "").strip()
        if last_sent_raw:
            try:
                last_dt = datetime.fromisoformat(last_sent_raw.replace("Z", "+00:00"))
                if last_dt.tzinfo is None:
                    last_dt = last_dt.replace(tzinfo=timezone.utc)
                age = datetime.now(timezone.utc) - last_dt
                if age < timedelta(days=args.skip_if_recent_days):
                    print(
                        f"[EmailNotifier] Skipping: digest already sent at {last_sent_raw} "
                        f"({age.total_seconds() / 3600:.1f}h ago < {args.skip_if_recent_days}d)."
                    )
                    return
            except ValueError:
                pass

    to_email = (args.to or os.environ.get("NOTIFY_EMAIL") or DEFAULT_EMAIL).strip() or DEFAULT_EMAIL
    digest = build_digest(window_days=args.window_days)
    md_text = render_markdown(digest)
    html_text = render_html(digest)

    DIGEST_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
    DIGEST_MD_PATH.write_text(md_text, encoding="utf-8")
    DIGEST_HTML_PATH.write_text(html_text, encoding="utf-8")

    step_summary = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if step_summary:
        try:
            with open(step_summary, "a", encoding="utf-8") as fh:
                fh.write("\n" + md_text + "\n")
        except Exception:
            pass

    if args.dry_run:
        print(f"[EmailNotifier] DRY RUN | to={to_email} | subject={digest['subject']}")
        print(f"[EmailNotifier] Saved {DIGEST_MD_PATH.name} and {DIGEST_HTML_PATH.name}")
        return

    method = send_email(to_email, digest["subject"], md_text, html_text)
    if method == "none_configured":
        msg = (
            "[EmailNotifier] Email NOT sent: configure SMTP_PASSWORD (Gmail App Password) "
            "or RESEND_API_KEY in GitHub Repository Secrets. Reports written to "
            f"{DIGEST_MD_PATH} and GITHUB_STEP_SUMMARY."
        )
        print(msg)
        if args.strict:
            raise SystemExit(2)
        return

    # Persist sent article URLs only when actually delivered
    prev_state = _load_json(DIGEST_STATE_PATH, {}) or {}
    new_urls = [a.get("url") for a in digest["news"]["new_articles"] if a.get("url")]
    merged_urls = list(dict.fromkeys(new_urls + prev_state.get("emailed_news_urls", [])))[:800]
    DIGEST_STATE_PATH.write_text(
        json.dumps(
            {
                "last_sent_utc": digest["generated_at_utc"],
                "recipient": to_email,
                "delivery_method": method,
                "last_subject": digest["subject"],
                "emailed_news_urls": merged_urls,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"[EmailNotifier] SENT via {method} to {to_email} | subject={digest['subject']}")


if __name__ == "__main__":
    main()
