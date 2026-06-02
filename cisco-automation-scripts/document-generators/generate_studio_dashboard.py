#!/usr/bin/env python3
"""
Generate a Splunk Dashboard Studio JSON file for the DEMO_ORG dashboard.
Output: demo_dashboard_studio.json
"""

import json
import os

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo_dashboard_studio.json")

# ---------------------------------------------------------------------------
# Helper: conditionallyVisible block
# ---------------------------------------------------------------------------

def cv(token, value):
    return {
        "conditionallyVisible": {
            "conditions": [
                {
                    "label": "",
                    "actions": [],
                    "match": "all",
                    "conditions": [
                        {
                            "fieldName": token,
                            "value": value,
                            "type": "token"
                        }
                    ]
                }
            ]
        }
    }


# ---------------------------------------------------------------------------
# INPUTS
# ---------------------------------------------------------------------------

sev_items = [
    {"label": "All",         "value": "*"},
    {"label": "Critical",    "value": "Critical"},
    {"label": "High",        "value": "High"},
    {"label": "Medium",      "value": "Medium"},
    {"label": "Low",         "value": "Low"},
    {"label": "Information", "value": "Information"},
]

inputs = {
    "input_view": {
        "type": "input.dropdown",
        "options": {
            "label": "View",
            "defaultValue": "typhoon",
            "items": [
                {"label": "▲ Potential Typhoon Events", "value": "typhoon"},
                {"label": "Live Detect (DEMO_ORG)",              "value": "live_detect"},
            ],
        },
        "token": "view_select",
    },
    "input_typhoon_time": {
        "type": "input.timerange",
        "options": {
            "label": "Typhoon Time Range",
            "defaultValue": {"earliest": "-24h@h", "latest": "now"},
        },
        "token": "typhoon_time",
    },
    "input_typhoon_sev": {
        "type": "input.dropdown",
        "options": {
            "label": "Severity",
            "defaultValue": "Critical",
            "items": sev_items,
        },
        "token": "typhoon_severity",
    },
    "input_ld_time": {
        "type": "input.timerange",
        "options": {
            "label": "Live Detect Time Range",
            "defaultValue": {"earliest": "-7d@d", "latest": "now"},
        },
        "token": "ld_time",
    },
    "input_ld_sev": {
        "type": "input.dropdown",
        "options": {
            "label": "Severity",
            "defaultValue": "*",
            "items": sev_items,
        },
        "token": "ld_severity",
    },
    "input_negate": {
        "type": "input.dropdown",
        "options": {
            "label": "Negate Severity",
            "defaultValue": "",
            "items": [
                {"label": "Show Selected",            "value": ""},
                {"label": "Exclude Selected (Negate)", "value": "NOT"},
            ],
        },
        "token": "negate_severity",
    },
    "input_source": {
        "type": "input.dropdown",
        "options": {
            "label": "Source",
            "defaultValue": "*",
            "items": [{"label": "All", "value": "*"}],
        },
        "token": "source_filter",
    },
    "input_assets": {
        "type": "input.dropdown",
        "options": {
            "label": "Assets",
            "defaultValue": "*",
            "items": [{"label": "All", "value": "*"}],
        },
        "token": "assets_filter",
    },
    "input_event_type": {
        "type": "input.dropdown",
        "options": {
            "label": "Event Type",
            "defaultValue": "*",
            "items": [{"label": "All", "value": "*"}],
        },
        "token": "event_type_filter",
    },
    "input_event_desc": {
        "type": "input.dropdown",
        "options": {
            "label": "Event Description",
            "defaultValue": "*",
            "items": [{"label": "All", "value": "*"}],
        },
        "token": "event_desc_filter",
    },
    "input_mitre_tactic": {
        "type": "input.dropdown",
        "options": {
            "label": "MITRE Tactic",
            "defaultValue": "*",
            "items": [{"label": "All", "value": "*"}],
        },
        "token": "mitre_tactic_filter",
    },
    "input_mitre_tech": {
        "type": "input.dropdown",
        "options": {
            "label": "MITRE Technique",
            "defaultValue": "*",
            "items": [{"label": "All", "value": "*"}],
        },
        "token": "mitre_technique_filter",
    },
}

# ---------------------------------------------------------------------------
# DATA SOURCES — SPL queries
# NOTE: $token$ strings must NOT be in f-strings to avoid dollar-sign expansion.
# ---------------------------------------------------------------------------

Q_SEVERITY_BREAKDOWN = (
    'index=ddn_demo_json\n'
    '| spath output=severity path="ddn0:match.matched_sig.severity"\n'
    '| eval severity=case(lower(severity)="informational" OR lower(severity)="none" OR isnull(severity) OR severity="", "Information", true(), severity)\n'
    '| stats count by severity\n'
    '| eval sort_key=case(severity="Critical",1,severity="High",2,severity="Medium",3,severity="Low",4,severity="Information",5,true(),6)\n'
    '| sort sort_key\n'
    '| fields - sort_key'
)

Q_EVENT_COUNT = (
    'index=ddn_demo_json\n'
    '| spath output=severity path="ddn0:match.matched_sig.severity"\n'
    '| eval severity=case(lower(severity)="informational" OR lower(severity)="none" OR isnull(severity) OR severity="", "Information", true(), severity)\n'
    '| search severity="$typhoon_severity$"\n'
    '| stats count as event_count\n'
    '| eval sev="$typhoon_severity$"\n'
    '| table event_count sev'
)

Q_TTP_TABLE = (
    'index=ddn_demo_json\n'
    '| spath output=event_description path="ddn0:match.matched_sig.name"\n'
    '| spath output=raw_tactic        path="ddn0:match.matched_sig.tactics{}"\n'
    '| spath output=raw_technique     path="ddn0:match.matched_sig.techniques{}"\n'
    '| eval asset=host\n'
    '| eval tactic_str=mvjoin(raw_tactic, "|")\n'
    '| eval technique_str=mvjoin(raw_technique, "|")\n'
    '| eval has_dns_exfil=if(match(technique_str,"T1048|T1041") OR match(event_description,"(?i)dns.*exfil|exfil.*dns|config.*dump"),"YES","NO")\n'
    '| eval has_lateral_movement=if(match(tactic_str,"TA0008") OR match(technique_str,"T1021"),"YES","NO")\n'
    '| mvexpand raw_tactic\n'
    '| lookup mitre_tactics tactic_id as raw_tactic OUTPUT tactic_name, tactic_description\n'
    '| eval raw_tactic=if(isnotnull(tactic_name), raw_tactic." - ".tactic_name.": ".tactic_description, raw_tactic)\n'
    '| fields - tactic_name tactic_description\n'
    '| stats values(raw_tactic) as mitre_tactic, first(raw_technique) as raw_technique, first(event_description) as event_description, first(asset) as asset, first(has_dns_exfil) as has_dns_exfil, first(has_lateral_movement) as has_lateral_movement by _cd\n'
    '| mvexpand raw_technique\n'
    '| lookup mitre_techniques technique_id as raw_technique OUTPUT technique_name, technique_description\n'
    '| eval raw_technique=if(isnotnull(technique_name), raw_technique." - ".technique_name.": ".technique_description, raw_technique)\n'
    '| fields - technique_name technique_description\n'
    '| stats values(mitre_tactic) as mitre_tactic, values(raw_technique) as mitre_technique, first(event_description) as event_description, first(asset) as asset, first(has_dns_exfil) as has_dns_exfil, first(has_lateral_movement) as has_lateral_movement by _cd\n'
    '| stats count as TotalEvents, values(mitre_tactic) as TacticsObserved, values(mitre_technique) as AllTechniques, max(has_dns_exfil) as HasDNSExfil, max(has_lateral_movement) as HasLateralMovement, sum(eval(if(has_dns_exfil="YES",1,0))) as DNSExfilEvents by asset\n'
    '| eval ThreatVerdict=case(HasDNSExfil="YES" AND HasLateralMovement="YES", "CRITICAL - Config Exfil + Lateral Movement", HasLateralMovement="YES" AND DNSExfilEvents=0, "LOW", true(), "UNKNOWN")\n'
    '| eval Attribution=case(HasDNSExfil="YES" AND HasLateralMovement="YES", "STRONG Salt Typhoon Alignment", HasLateralMovement="YES", "Monitoring Lateral Movement", true(), "Unknown")\n'
    '| rename asset as Assets\n'
    '| table TotalEvents Assets ThreatVerdict Attribution HasDNSExfil HasLateralMovement DNSExfilEvents TacticsObserved AllTechniques\n'
    '| sort - TotalEvents'
)

Q_TYPHOON_EVENTS = (
    'index=ddn_demo_json\n'
    '| spath output=severity          path="ddn0:match.matched_sig.severity"\n'
    '| spath output=event_description path="ddn0:match.matched_sig.name"\n'
    '| spath output=raw_tactic        path="ddn0:match.matched_sig.tactics{}"\n'
    '| spath output=raw_technique     path="ddn0:match.matched_sig.techniques{}"\n'
    '| spath output=sig_id            path="ddn0:match.matched_sig.id"\n'
    '| rex field=_raw max_match=1 "\"event_type\"\\s*:\\s*\"(?<event_type>[^\"]+)\""\n'
    '| eval asset=host\n'
    '| eval severity=case(lower(severity)="informational" OR lower(severity)="none" OR isnull(severity) OR severity="", "Information", true(), severity)\n'
    '| eval event_type=coalesce(event_type, "ddn0_match")\n'
    '| eval context=coalesce(tostring(sig_id), "-")\n'
    '| eval subject="-"\n'
    '| eval facility=source\n'
    '| search $negate_severity$ severity="$typhoon_severity$"\n'
    '  source="$source_filter$"\n'
    '  asset="$assets_filter$"\n'
    '  event_type="$event_type_filter$"\n'
    '  event_description="$event_desc_filter$"\n'
    '  raw_tactic="$mitre_tactic_filter$"\n'
    '  raw_technique="$mitre_technique_filter$"\n'
    '  subject="$subject_filter$"\n'
    '  facility="$facility_filter$"\n'
    '| mvexpand raw_tactic\n'
    '| lookup mitre_tactics tactic_id as raw_tactic OUTPUT tactic_name, tactic_description\n'
    '| eval raw_tactic=if(isnotnull(tactic_name), raw_tactic." - ".tactic_name.": ".tactic_description, raw_tactic)\n'
    '| fields - tactic_name tactic_description\n'
    '| stats values(raw_tactic) as mitre_tactic, first(raw_technique) as raw_technique, first(severity) as severity, first(event_description) as event_description, first(asset) as asset, first(event_type) as event_type, first(context) as context, first(subject) as subject, first(facility) as facility, first(source) as source by _cd, _time\n'
    '| mvexpand raw_technique\n'
    '| lookup mitre_techniques technique_id as raw_technique OUTPUT technique_name, technique_description\n'
    '| eval raw_technique=if(isnotnull(technique_name), raw_technique." - ".technique_name.": ".technique_description, raw_technique)\n'
    '| fields - technique_name technique_description\n'
    '| stats values(mitre_tactic) as mitre_tactic, values(raw_technique) as mitre_technique, first(severity) as severity, first(event_description) as event_description, first(asset) as asset, first(event_type) as event_type, first(context) as context, first(subject) as subject, first(facility) as facility, first(source) as source by _cd, _time\n'
    '| eval Warning="!! POTENTIAL SALT TYPHOON ATTACK"\n'
    '| eval Time=strftime(_time,"%Y-%m-%d %H:%M:%S.%N UTC")\n'
    '| rename asset as Assets, source as Source, event_description as "Event Description", mitre_tactic as "MITRE Tactic", mitre_technique as "MITRE Technique", event_type as "Event Type", context as Context, subject as Subject, facility as Facility\n'
    '| table Warning Time Assets Source "Event Description" "MITRE Tactic" "MITRE Technique" "Event Type" Context Subject Facility\n'
    '| sort - Time'
)

Q_LD_EVENTS = (
    'index=ddn_demo_json\n'
    '| spath output=severity          path="ddn0:match.matched_sig.severity"\n'
    '| spath output=event_description path="ddn0:match.matched_sig.name"\n'
    '| spath output=raw_tactic        path="ddn0:match.matched_sig.tactics{}"\n'
    '| spath output=raw_technique     path="ddn0:match.matched_sig.techniques{}"\n'
    '| spath output=sig_id            path="ddn0:match.matched_sig.id"\n'
    '| rex field=_raw max_match=1 "\"event_type\"\\s*:\\s*\"(?<event_type>[^\"]+)\""\n'
    '| eval asset=host\n'
    '| eval severity=case(lower(severity)="informational" OR lower(severity)="none" OR isnull(severity) OR severity="", "Information", true(), severity)\n'
    '| eval event_type=coalesce(event_type, "ddn0_match")\n'
    '| eval context=coalesce(tostring(sig_id), "-")\n'
    '| eval subject="-"\n'
    '| eval facility=source\n'
    '| search $negate_severity$ severity="$ld_severity$"\n'
    '  source="$source_filter$"\n'
    '  asset="$assets_filter$"\n'
    '  event_type="$event_type_filter$"\n'
    '  event_description="$event_desc_filter$"\n'
    '  raw_tactic="$mitre_tactic_filter$"\n'
    '  raw_technique="$mitre_technique_filter$"\n'
    '  subject="$subject_filter$"\n'
    '  facility="$facility_filter$"\n'
    '| mvexpand raw_tactic\n'
    '| lookup mitre_tactics tactic_id as raw_tactic OUTPUT tactic_name, tactic_description\n'
    '| eval raw_tactic=if(isnotnull(tactic_name), raw_tactic." - ".tactic_name.": ".tactic_description, raw_tactic)\n'
    '| fields - tactic_name tactic_description\n'
    '| stats values(raw_tactic) as mitre_tactic, first(raw_technique) as raw_technique, first(severity) as severity, first(event_description) as event_description, first(asset) as asset, first(event_type) as event_type, first(context) as context, first(subject) as subject, first(facility) as facility, first(source) as source by _cd, _time\n'
    '| mvexpand raw_technique\n'
    '| lookup mitre_techniques technique_id as raw_technique OUTPUT technique_name, technique_description\n'
    '| eval raw_technique=if(isnotnull(technique_name), raw_technique." - ".technique_name.": ".technique_description, raw_technique)\n'
    '| fields - technique_name technique_description\n'
    '| stats values(mitre_tactic) as mitre_tactic, values(raw_technique) as mitre_technique, first(severity) as severity, first(event_description) as event_description, first(asset) as asset, first(event_type) as event_type, first(context) as context, first(subject) as subject, first(facility) as facility, first(source) as source by _cd, _time\n'
    '| eval Time=strftime(_time,"%Y-%m-%d %H:%M:%S.%N UTC")\n'
    '| rename asset as Assets, source as Source, severity as Severity, event_description as "Event Description", mitre_tactic as "MITRE Tactic", mitre_technique as "MITRE Technique", event_type as "Event Type", context as Context, subject as Subject, facility as Facility\n'
    '| table Time Severity Assets Source "Event Description" "MITRE Tactic" "MITRE Technique" "Event Type" Context Subject Facility\n'
    '| sort - Time'
)

data_sources = {
    "ds_severity_breakdown": {
        "type": "ds.search",
        "options": {
            "query": Q_SEVERITY_BREAKDOWN,
            "queryParameters": {
                "earliest": "$typhoon_time.earliest$",
                "latest":   "$typhoon_time.latest$",
            },
        },
    },
    "ds_event_count": {
        "type": "ds.search",
        "options": {
            "query": Q_EVENT_COUNT,
            "queryParameters": {
                "earliest": "$typhoon_time.earliest$",
                "latest":   "$typhoon_time.latest$",
            },
        },
    },
    "ds_ttp_table": {
        "type": "ds.search",
        "options": {
            "query": Q_TTP_TABLE,
            "queryParameters": {
                "earliest": "$typhoon_time.earliest$",
                "latest":   "$typhoon_time.latest$",
            },
        },
    },
    "ds_typhoon_events": {
        "type": "ds.search",
        "options": {
            "query": Q_TYPHOON_EVENTS,
            "queryParameters": {
                "earliest": "$typhoon_time.earliest$",
                "latest":   "$typhoon_time.latest$",
            },
        },
    },
    "ds_ld_events": {
        "type": "ds.search",
        "options": {
            "query": Q_LD_EVENTS,
            "queryParameters": {
                "earliest": "$ld_time.earliest$",
                "latest":   "$ld_time.latest$",
            },
        },
    },
}

# ---------------------------------------------------------------------------
# VISUALIZATIONS
# ---------------------------------------------------------------------------

visualizations = {
    "viz_t_nav_current": {
        "type": "splunk.markdown",
        "options": {
            "markdown": "## CURRENT VIEW: ▲ Potential Typhoon Events",
        },
    },
    "viz_t_nav_switch": {
        "type": "splunk.markdown",
        "options": {
            "markdown": "## Switch to Live Detect (DEMO_ORG) →",
        },
        "eventHandlers": [
            {
                "type": "drilldown.setToken",
                "options": {
                    "tokens": [
                        {"token": "view_select",      "value": "live_detect"},
                        {"token": "form.view_select",  "value": "live_detect"},
                    ]
                },
            }
        ],
    },
    "viz_severity_breakdown": {
        "type": "splunk.bar",
        "dataSources": {"primary": "ds_severity_breakdown"},
        "options": {
            "seriesColors": ["#D41F1F", "#FF6600", "#FF8C00", "#FFD700", "#6E7681"],
            "fieldColors": {
                "Critical":    "#D41F1F",
                "High":        "#FF6600",
                "Medium":      "#FF8C00",
                "Low":         "#FFD700",
                "Information": "#6E7681",
            },
            "xAxisTitleText":  "",
            "yAxisTitleText":  "count",
            "orientation":     "horizontal",
            "legendDisplay":   "off",
            "dataValuesDisplay": "all",
        },
        "eventHandlers": [
            {
                "type": "drilldown.setToken",
                "options": {
                    "tokens": [
                        {"token": "typhoon_severity",      "value": "$name$"},
                        {"token": "form.typhoon_severity",  "value": "$name$"},
                    ]
                },
            }
        ],
    },
    "viz_event_count": {
        "type": "splunk.singlevalue",
        "dataSources": {"primary": "ds_event_count"},
        "options": {
            "majorField":       "event_count",
            "underLabel":       "$typhoon_severity$ Events",
            "colorMode":        "block",
            "useColors":        1,
            "trendDisplay":     "off",
            "numberPrecision":  "0",
            "backgroundColor":  "#D41F1F",
            "colorConfig": {
                "type":  "categorical",
                "field": "sev",
                "colors": {
                    "Critical":    "#D41F1F",
                    "Medium":      "#FF8C00",
                    "Low":         "#FFD700",
                    "Information": "#6E7681",
                    "default":     "#1a1c2b",
                },
            },
        },
        "eventHandlers": [
            {
                "type": "drilldown.setToken",
                "options": {
                    "tokens": [
                        {"token": "view_select",      "value": "live_detect"},
                        {"token": "form.view_select",  "value": "live_detect"},
                        {"token": "ld_severity",       "value": "$typhoon_severity$"},
                        {"token": "form.ld_severity",  "value": "$typhoon_severity$"},
                    ]
                },
            }
        ],
    },
    "viz_ttp_table": {
        "type": "splunk.table",
        "dataSources": {"primary": "ds_ttp_table"},
        "options": {"count": 10},
        "eventHandlers": [
            {
                "type": "drilldown.setToken",
                "options": {
                    "tokens": [
                        {"token": "view_select",        "value": "live_detect"},
                        {"token": "form.view_select",    "value": "live_detect"},
                        {"token": "assets_filter",       "value": "$row.Assets$"},
                        {"token": "form.assets_filter",  "value": "$row.Assets$"},
                    ]
                },
            }
        ],
    },
    "viz_typhoon_events": {
        "type": "splunk.table",
        "dataSources": {"primary": "ds_typhoon_events"},
        "options": {"count": 20},
        "eventHandlers": [
            {
                "type": "drilldown.setToken",
                "options": {
                    "tokens": [
                        {"token": "view_select",        "value": "live_detect"},
                        {"token": "form.view_select",    "value": "live_detect"},
                        {"token": "assets_filter",       "value": "$row.Assets$"},
                        {"token": "form.assets_filter",  "value": "$row.Assets$"},
                        {"token": "ld_severity",         "value": "$typhoon_severity$"},
                        {"token": "form.ld_severity",    "value": "$typhoon_severity$"},
                    ]
                },
            }
        ],
    },
    "viz_ld_nav_current": {
        "type": "splunk.markdown",
        "options": {
            "markdown": "## CURRENT VIEW: Live Detect (DEMO_ORG)",
        },
    },
    "viz_ld_nav_switch": {
        "type": "splunk.markdown",
        "options": {
            "markdown": "← Switch to Potential Typhoon Events",
        },
        "eventHandlers": [
            {
                "type": "drilldown.setToken",
                "options": {
                    "tokens": [
                        {"token": "view_select",      "value": "typhoon"},
                        {"token": "form.view_select",  "value": "typhoon"},
                    ]
                },
            }
        ],
    },
    "viz_ld_events": {
        "type": "splunk.table",
        "dataSources": {"primary": "ds_ld_events"},
        "options": {"count": 20},
    },
}

# ---------------------------------------------------------------------------
# LAYOUT STRUCTURE
# ---------------------------------------------------------------------------

def make_item(item_id, x, y, w, h, token, value):
    """Return a layout structure entry with conditionallyVisible."""
    entry = {
        "item":     item_id,
        "type":     "block",
        "position": {"x": x, "y": y, "w": w, "h": h},
    }
    entry.update(cv(token, value))
    return entry


structure = [
    # --- Typhoon view ---
    make_item("viz_t_nav_current",     x=0,   y=0,   w=600, h=50,  token="view_select", value="typhoon"),
    make_item("viz_t_nav_switch",      x=600, y=0,   w=600, h=50,  token="view_select", value="typhoon"),
    make_item("viz_severity_breakdown",x=0,   y=60,  w=800, h=250, token="view_select", value="typhoon"),
    make_item("viz_event_count",       x=810, y=60,  w=390, h=250, token="view_select", value="typhoon"),
    make_item("viz_ttp_table",         x=0,   y=320, w=1200,h=300, token="view_select", value="typhoon"),
    make_item("viz_typhoon_events",    x=0,   y=630, w=1200,h=400, token="view_select", value="typhoon"),
    # --- Live Detect view ---
    make_item("viz_ld_nav_current",    x=0,   y=0,   w=600, h=50,  token="view_select", value="live_detect"),
    make_item("viz_ld_nav_switch",     x=600, y=0,   w=600, h=50,  token="view_select", value="live_detect"),
    make_item("viz_ld_events",         x=0,   y=60,  w=1200,h=500, token="view_select", value="live_detect"),
]

layout = {
    "type": "absolute",
    "options": {"width": 1200, "height": 1080},
    "globalInputs": list(inputs.keys()),
    "structure": structure,
}

# ---------------------------------------------------------------------------
# DEFAULTS
# ---------------------------------------------------------------------------

defaults = {
    "tokens": {
        "view_select":            "typhoon",
        "form.view_select":       "typhoon",
        "typhoon_severity":       "Critical",
        "form.typhoon_severity":  "Critical",
        "negate_severity":        "",
        "source_filter":          "*",
        "assets_filter":          "*",
        "event_type_filter":      "*",
        "event_desc_filter":      "*",
        "mitre_tactic_filter":    "*",
        "mitre_technique_filter": "*",
        "subject_filter":         "*",
        "facility_filter":        "*",
        "ld_severity":            "*",
        "form.ld_severity":       "*",
    }
}

# ---------------------------------------------------------------------------
# ASSEMBLE DASHBOARD
# ---------------------------------------------------------------------------

dashboard = {
    "title":          "DEMO_ORG - Live Detect & Potential Typhoon Events",
    "description":    "Dual-view Splunk Dashboard Studio dashboard for DEMO_ORG: Potential Salt Typhoon Events and Live Detect (DEMO_ORG) views.",
    "visualizations": visualizations,
    "dataSources":    data_sources,
    "inputs":         inputs,
    "layout":         layout,
    "defaults":       defaults,
}

# ---------------------------------------------------------------------------
# WRITE OUTPUT
# ---------------------------------------------------------------------------

output_json = json.dumps(dashboard, indent=2)

with open(OUTPUT_PATH, "w", encoding="utf-8") as fh:
    fh.write(output_json)

print("Dashboard Studio JSON written to:", OUTPUT_PATH)

# Validate round-trip
with open(OUTPUT_PATH, "r", encoding="utf-8") as fh:
    parsed = json.load(fh)

# Spot-check key sections
assert "visualizations" in parsed
assert "dataSources"    in parsed
assert "inputs"         in parsed
assert "layout"         in parsed
assert "defaults"       in parsed

# Verify $token$ dollar signs survived verbatim
q = parsed["dataSources"]["ds_event_count"]["options"]["query"]
assert "$typhoon_severity$" in q, "Token not found in ds_event_count query"

q2 = parsed["dataSources"]["ds_typhoon_events"]["options"]["query"]
assert "$negate_severity$"    in q2
assert "$source_filter$"      in q2
assert "$assets_filter$"      in q2
assert "$mitre_tactic_filter$" in q2

print("Validation passed. All assertions OK.")
print("Total visualizations:", len(parsed["visualizations"]))
print("Total data sources:  ", len(parsed["dataSources"]))
print("Total inputs:        ", len(parsed["inputs"]))
print("Layout type:         ", parsed["layout"]["type"])
