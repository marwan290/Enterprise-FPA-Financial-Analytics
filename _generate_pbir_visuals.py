# -*- coding: utf-8 -*-
"""Generate executive-grade PBIR visuals for Enterprise_FPA_Financial_Analytics.Report."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(r"E:\Enterprise FP&A & General Ledger Analytics")
REPORT = ROOT / "Enterprise_FPA_Financial_Analytics.Report" / "definition" / "pages"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"

NAVY = "#0B1F33"
ACCENT = "#1F4E79"
TEAL = "#0E7C7B"
SKY = "#4A90A4"
CRIMSON = "#B42318"
GREEN = "#2E7D32"
AMBER = "#C47B0A"
CANVAS = "#F5F7FA"
PANEL = "#FFFFFF"
RULE = "#D7DEE7"
MUTED = "#5B6B7C"


def lit(value: str) -> dict:
    return {"expr": {"Literal": {"Value": value}}}


def solid(hex_color: str) -> dict:
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{hex_color}'"}}}}}


def col(entity: str, prop: str, display: str | None = None) -> dict:
    p = {
        "field": {
            "Column": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": display or prop,
    }
    if display and display != prop:
        p["displayName"] = display
    return p


def meas(entity: str, prop: str, display: str | None = None) -> dict:
    p = {
        "field": {
            "Measure": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": display or prop,
    }
    if display and display != prop:
        p["displayName"] = display
    return p


def vco_chrome(title: str | None = None, padding: float = 4) -> dict:
    vco: dict = {
        "background": [
            {
                "properties": {
                    "show": lit("true"),
                    "color": solid(PANEL),
                    "transparency": lit("0D"),
                }
            }
        ],
        "border": [
            {
                "properties": {
                    "show": lit("true"),
                    "color": solid(RULE),
                    "radius": lit("4D"),
                    "width": lit("1D"),
                }
            }
        ],
        "visualHeader": [{"properties": {"show": lit("false")}}],
        "padding": [
            {
                "properties": {
                    "top": lit(f"{padding}D"),
                    "bottom": lit(f"{padding}D"),
                    "left": lit(f"{padding}D"),
                    "right": lit(f"{padding}D"),
                }
            }
        ],
    }
    if title:
        vco["title"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit(f"'{title}'"),
                    "fontColor": solid(ACCENT),
                    "fontSize": lit("10D"),
                    "fontFamily": lit("'Segoe UI Semibold'"),
                }
            }
        ]
    return vco


def write_visual(page: str, name: str, payload: dict) -> None:
    folder = REPORT / page / "visuals" / name
    folder.mkdir(parents=True, exist_ok=True)
    payload = {"$schema": SCHEMA, "name": name, **payload}
    (folder / "visual.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def shape_rect(x, y, z, w, h, fill, tab) -> dict:
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "shape",
            "objects": {
                "shape": [{"properties": {"tileShape": lit("'rectangle'")}}],
                "fill": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "fillColor": solid(fill),
                            "transparency": lit("0D"),
                        }
                    }
                ],
                "outline": [{"properties": {"show": lit("false")}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [
                    {
                        "properties": {
                            "top": lit("0D"),
                            "bottom": lit("0D"),
                            "left": lit("0D"),
                            "right": lit("0D"),
                        }
                    }
                ],
            },
        },
    }


def textbox(x, y, z, w, h, text, size_px, color, tab, align="left", bold=True) -> dict:
    family = "Segoe UI Semibold" if bold else "Segoe UI"
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": text,
                                            "textStyle": {
                                                "fontFamily": family,
                                                "fontSize": f"{size_px}px",
                                                "color": color,
                                            },
                                        }
                                    ],
                                    "horizontalTextAlignment": align,
                                }
                            ]
                        }
                    }
                ]
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "padding": [
                    {
                        "properties": {
                            "top": lit("0D"),
                            "bottom": lit("0D"),
                            "left": lit("0D"),
                            "right": lit("0D"),
                        }
                    }
                ],
            },
        },
    }


def slicer(x, y, z, w, h, entity, prop, header, tab, sync: str | None = None) -> dict:
    visual = {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [col(entity, prop)]}}},
        "objects": {
            "data": [{"properties": {"mode": lit("'Dropdown'")}}],
            "header": [
                {
                    "properties": {
                        "show": lit("true"),
                        "text": lit(f"'{header}'"),
                        "fontColor": solid(MUTED),
                        "textSize": lit("9D"),
                        "fontFamily": lit("'Segoe UI Semibold'"),
                    }
                }
            ],
            "items": [
                {
                    "properties": {
                        "fontColor": solid(NAVY),
                        "textSize": lit("9D"),
                        "fontFamily": lit("'Segoe UI'"),
                    }
                }
            ],
        },
        "visualContainerObjects": {
            "background": [
                {
                    "properties": {
                        "show": lit("true"),
                        "color": solid(PANEL),
                        "transparency": lit("0D"),
                    }
                }
            ],
            "border": [
                {
                    "properties": {
                        "show": lit("true"),
                        "color": solid(RULE),
                        "radius": lit("4D"),
                    }
                }
            ],
            "visualHeader": [{"properties": {"show": lit("false")}}],
            "padding": [
                {
                    "properties": {
                        "top": lit("4D"),
                        "bottom": lit("4D"),
                        "left": lit("6D"),
                        "right": lit("6D"),
                    }
                }
            ],
        },
        "drillFilterOtherVisuals": True,
    }
    if sync:
        visual["syncGroup"] = {
            "groupName": sync,
            "fieldChanges": True,
            "filterChanges": True,
        }
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": visual,
    }


def kpi_card(x, y, z, w, h, measure, yoy, title, tab, units="1000000D") -> dict:
    """New card: primary KPI + YoY reference label in one tile (no blank companion)."""
    query_state = {"Data": {"projections": [meas("_Measures", measure)]}}
    if yoy:
        query_state["ReferenceLabels"] = {
            "projections": [meas("_Measures", yoy, "YoY %")]
        }
    objects: dict = {
        "label": [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit(f"'{title}'"),
                    "color": solid(MUTED),
                    "fontSize": lit("10D"),
                    "fontFamily": lit("'Segoe UI'"),
                },
                "selector": {"id": "default"},
            }
        ],
        "value": [
            {
                "properties": {
                    "fontSize": lit("20D"),
                    "fontFamily": lit("'Segoe UI Semibold'"),
                    "color": solid(NAVY),
                    "labelDisplayUnits": lit(units),
                    "labelPrecision": lit("2L"),
                },
                "selector": {"id": "default"},
            }
        ],
        "outline": [
            {
                "properties": {"show": lit("false")},
                "selector": {"id": "default"},
            }
        ],
        "accentBar": [
            {
                "properties": {
                    "show": lit("true"),
                    "position": lit("'Left'"),
                    "width": lit("3D"),
                    "color": solid(TEAL),
                },
                "selector": {"id": "default"},
            }
        ],
    }
    if yoy:
        objects["referenceLabel"] = [
            {"properties": {"show": lit("true")}}
        ]
        objects["referenceLabelValue"] = [
            {
                "properties": {
                    "fontSize": lit("11D"),
                    "fontFamily": lit("'Segoe UI Semibold'"),
                    "color": solid(ACCENT),
                    "labelDisplayUnits": lit("0D"),
                    "labelPrecision": lit("1L"),
                },
                "selector": {"id": "default"},
            }
        ]
        objects["referenceLabelTitle"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit("'YoY %'"),
                    "fontSize": lit("8D"),
                    "color": solid(MUTED),
                },
                "selector": {"id": "default"},
            }
        ]
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "cardVisual",
            "query": {"queryState": query_state},
            "objects": objects,
            "visualContainerObjects": vco_chrome(title=None, padding=4),
            "drillFilterOtherVisuals": True,
        },
    }


def plain_card(x, y, z, w, h, measure, title, tab, units="1000000D", font="18D") -> dict:
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "card",
            "query": {
                "queryState": {"Values": {"projections": [meas("_Measures", measure)]}}
            },
            "objects": {
                "labels": [
                    {
                        "properties": {
                            "color": solid(NAVY),
                            "fontSize": lit(font),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                            "labelDisplayUnits": lit(units),
                            "labelPrecision": lit("2L"),
                        }
                    }
                ],
                "categoryLabels": [
                    {
                        "properties": {
                            "show": lit("false"),
                        }
                    }
                ],
            },
            "visualContainerObjects": vco_chrome(title=title, padding=6),
            "drillFilterOtherVisuals": True,
        },
    }


def line_chart(x, y, z, w, h, cats, ys, title, tab, colors=None) -> dict:
    data_point = []
    if colors:
        for meta, color in colors:
            data_point.append(
                {"properties": {"fill": solid(color)}, "selector": {"metadata": meta}}
            )
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "lineChart",
            "query": {
                "queryState": {
                    "Category": {"projections": cats},
                    "Y": {"projections": ys},
                }
            },
            "objects": {
                "legend": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "position": lit("'TopCenter'"),
                            "fontSize": lit("8D"),
                        }
                    }
                ],
                "categoryAxis": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "labelColor": solid(MUTED),
                            "fontSize": lit("8D"),
                        }
                    }
                ],
                "valueAxis": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "labelColor": solid(MUTED),
                            "fontSize": lit("8D"),
                            "gridlineShow": lit("true"),
                            "gridlineColor": solid(RULE),
                            "labelDisplayUnits": lit("1000000D"),
                        }
                    }
                ],
                **({"dataPoint": data_point} if data_point else {}),
            },
            "visualContainerObjects": vco_chrome(title=title),
            "drillFilterOtherVisuals": True,
        },
    }


def clustered_bar(
    x, y, z, w, h, cats, ys, title, tab, sort_measure=None, color=TEAL, top_n=None
) -> dict:
    visual = {
        "visualType": "clusteredBarChart",
        "query": {
            "queryState": {
                "Category": {"projections": cats},
                "Y": {"projections": ys},
            }
        },
        "objects": {
            "legend": [{"properties": {"show": lit("false")}}],
            "categoryAxis": [
                {
                    "properties": {
                        "show": lit("true"),
                        "labelColor": solid(MUTED),
                        "fontSize": lit("8D"),
                        "maxMarginFactor": lit("40L"),
                        "innerPadding": lit("20L"),
                    }
                }
            ],
            "valueAxis": [
                {
                    "properties": {
                        "show": lit("true"),
                        "labelColor": solid(MUTED),
                        "fontSize": lit("8D"),
                        "gridlineShow": lit("true"),
                        "gridlineColor": solid(RULE),
                        "labelDisplayUnits": lit("1000000D"),
                        "start": lit("0D"),
                    }
                }
            ],
            "dataPoint": [{"properties": {"fill": solid(color)}}],
        },
        "visualContainerObjects": vco_chrome(title=title),
        "drillFilterOtherVisuals": True,
    }
    if sort_measure:
        entity, prop = sort_measure
        visual["query"]["sortDefinition"] = {
            "sort": [
                {
                    "field": {
                        "Measure": {
                            "Expression": {"SourceRef": {"Entity": entity}},
                            "Property": prop,
                        }
                    },
                    "direction": "Descending",
                }
            ],
            "isDefaultSort": True,
        }
    payload = {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": visual,
    }
    if top_n:
        # PBIR schema requires filter type VisualTopN with Condition.VisualTopN.ItemCount
        # (not Condition.TopN). Ranking uses the visual sortDefinition.
        cat_entity, cat_prop, _meas_entity, _meas_prop, n = top_n
        payload["filterConfig"] = {
            "filters": [
                {
                    "name": f"topn_{cat_prop}",
                    "type": "VisualTopN",
                    "field": {
                        "Column": {
                            "Expression": {"SourceRef": {"Entity": cat_entity}},
                            "Property": cat_prop,
                        }
                    },
                    "filter": {
                        "Version": 2,
                        "From": [{"Name": "c", "Entity": cat_entity, "Type": 0}],
                        "Where": [
                            {
                                "Condition": {
                                    "VisualTopN": {"ItemCount": int(n)}
                                }
                            }
                        ],
                    },
                }
            ]
        }
    return payload


def clustered_column(x, y, z, w, h, cats, ys, title, tab, colors=None) -> dict:
    data_point = []
    if colors:
        for meta, color in colors:
            data_point.append(
                {"properties": {"fill": solid(color)}, "selector": {"metadata": meta}}
            )
    elif len(ys) == 1:
        data_point = [{"properties": {"fill": solid(ACCENT)}}]
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "clusteredColumnChart",
            "query": {
                "queryState": {
                    **({"Category": {"projections": cats}} if cats else {}),
                    "Y": {"projections": ys},
                }
            },
            "objects": {
                "legend": [
                    {
                        "properties": {
                            "show": lit("true" if len(ys) > 1 else "false"),
                            "position": lit("'TopCenter'"),
                            "fontSize": lit("8D"),
                        }
                    }
                ],
                "categoryAxis": [
                    {
                        "properties": {
                            "show": lit("true" if cats else "false"),
                            "labelColor": solid(MUTED),
                            "fontSize": lit("8D"),
                        }
                    }
                ],
                "valueAxis": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "labelColor": solid(MUTED),
                            "fontSize": lit("8D"),
                            "gridlineShow": lit("true"),
                            "gridlineColor": solid(RULE),
                            "labelDisplayUnits": lit("1000000D"),
                            "start": lit("0D"),
                        }
                    }
                ],
                **({"dataPoint": data_point} if data_point else {}),
            },
            "visualContainerObjects": vco_chrome(title=title),
            "drillFilterOtherVisuals": True,
        },
    }


def waterfall(x, y, z, w, h, cats, ys, title, tab) -> dict:
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "waterfallChart",
            "query": {
                "queryState": {
                    "Category": {"projections": cats},
                    "Y": {"projections": ys},
                }
            },
            "objects": {
                "legend": [{"properties": {"show": lit("false")}}],
                "sentimentColors": [
                    {
                        "properties": {
                            "increaseFill": solid(TEAL),
                            "decreaseFill": solid(CRIMSON),
                            "totalFill": solid(ACCENT),
                        }
                    }
                ],
                "categoryAxis": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "labelColor": solid(MUTED),
                            "fontSize": lit("8D"),
                        }
                    }
                ],
                "valueAxis": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "labelColor": solid(MUTED),
                            "fontSize": lit("8D"),
                            "labelDisplayUnits": lit("1000000D"),
                        }
                    }
                ],
            },
            "visualContainerObjects": vco_chrome(title=title),
            "drillFilterOtherVisuals": False,
        },
    }


def matrix(x, y, z, w, h, rows, values, title, tab, filter_cfg=None) -> dict:
    payload = {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "pivotTable",
            "query": {
                "queryState": {
                    "Rows": {"projections": rows},
                    "Values": {"projections": values},
                }
            },
            "objects": {
                "grid": [
                    {
                        "properties": {
                            "gridVertical": lit("false"),
                            "gridHorizontal": lit("true"),
                            "gridHorizontalColor": solid(RULE),
                            "rowPadding": lit("2D"),
                        }
                    }
                ],
                "columnHeaders": [
                    {
                        "properties": {
                            "fontColor": solid(PANEL),
                            "backColor": solid(ACCENT),
                            "fontSize": lit("9D"),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                            "autoSizeColumnWidth": lit("true"),
                        }
                    }
                ],
                "rowHeaders": [
                    {
                        "properties": {
                            "fontColor": solid(NAVY),
                            "fontSize": lit("9D"),
                            "fontFamily": lit("'Segoe UI'"),
                        }
                    }
                ],
                "values": [
                    {
                        "properties": {
                            "fontColor": solid(NAVY),
                            "fontSize": lit("9D"),
                            "bandedRowBackColor": solid(CANVAS),
                        }
                    }
                ],
            },
            "visualContainerObjects": vco_chrome(title=title),
            "drillFilterOtherVisuals": True,
        },
    }
    if filter_cfg:
        payload["filterConfig"] = filter_cfg
    return payload


def table_ex(x, y, z, w, h, values, title, tab) -> dict:
    return {
        "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab},
        "visual": {
            "visualType": "tableEx",
            "query": {
                "queryState": {"Values": {"projections": values}},
                "sortDefinition": {
                    "sort": [
                        {
                            "field": {
                                "Column": {
                                    "Expression": {"SourceRef": {"Entity": "GL"}},
                                    "Property": "Date",
                                }
                            },
                            "direction": "Ascending",
                        }
                    ],
                    "isDefaultSort": True,
                },
            },
            "objects": {
                "grid": [
                    {
                        "properties": {
                            "gridHorizontal": lit("true"),
                            "gridHorizontalColor": solid(RULE),
                            "rowPadding": lit("2D"),
                        }
                    }
                ],
                "columnHeaders": [
                    {
                        "properties": {
                            "fontColor": solid(PANEL),
                            "backColor": solid(NAVY),
                            "fontSize": lit("9D"),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                            "autoSizeColumnWidth": lit("true"),
                        }
                    }
                ],
                "values": [
                    {
                        "properties": {
                            "fontColor": solid(NAVY),
                            "fontSize": lit("8D"),
                            "bandedRowBackColor": solid(CANVAS),
                        }
                    }
                ],
                "total": [
                    {
                        "properties": {
                            "totals": lit("true"),
                            "fontFamily": lit("'Segoe UI Semibold'"),
                            "backColor": solid(CANVAS),
                        }
                    }
                ],
            },
            "visualContainerObjects": vco_chrome(title=title),
            "drillFilterOtherVisuals": True,
        },
    }


def categorical_filter(entity: str, prop: str, value: str, name: str) -> dict:
    return {
        "name": name,
        "field": {
            "Column": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "type": "Categorical",
        "filter": {
            "Version": 2,
            "From": [{"Name": "f", "Entity": entity, "Type": 0}],
            "Where": [
                {
                    "Condition": {
                        "In": {
                            "Expressions": [
                                {
                                    "Column": {
                                        "Expression": {"SourceRef": {"Source": "f"}},
                                        "Property": prop,
                                    }
                                }
                            ],
                            "Values": [[{"Literal": {"Value": f"'{value}'"}}]],
                        }
                    }
                }
            ],
        },
    }


def clear_visuals(page: str) -> None:
    visuals_root = REPORT / page / "visuals"
    if visuals_root.exists():
        shutil.rmtree(visuals_root)
    visuals_root.mkdir(parents=True, exist_ok=True)


def update_page(page: str, display_name: str, filters=None, interactions=None) -> None:
    payload = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
        "name": page,
        "displayName": display_name,
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "objects": {
            "background": [
                {
                    "properties": {
                        "color": solid(CANVAS),
                        "transparency": lit("0D"),
                    }
                }
            ],
            "outspacePane": [
                {
                    "properties": {
                        "backgroundColor": solid(PANEL),
                        "foregroundColor": solid(NAVY),
                    }
                }
            ],
        },
    }
    if filters:
        payload["filterConfig"] = {"filters": filters}
    if interactions:
        payload["visualInteractions"] = interactions
    (REPORT / page / "page.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


# Layout constants: banner 44px, slicer band below banner (no overlap)
BANNER_H = 44
SLICER_Y = 52
SLICER_H = 56
CONTENT_Y = 116


def build_exec() -> None:
    page = "page_exec_summary"
    clear_visuals(page)
    update_page(page, "Executive Summary")
    visuals = {
        "14d4ca3184b24844af90": shape_rect(0, 0, 0, 1280, BANNER_H, NAVY, 0),
        "418c0b8e426f413c8add": textbox(
            16, 8, 100, 420, 28, "Executive Summary", 20, "#FFFFFF", 100
        ),
        # slicers entirely below banner
        "dfb6e8896bfc4f75b8c7": slicer(
            16, SLICER_Y, 200, 140, SLICER_H, "Calendar", "Year", "Year", 200, "SyncYear"
        ),
        "208bc4c5b2b7475a9959": slicer(
            164,
            SLICER_Y,
            200,
            170,
            SLICER_H,
            "Territory",
            "Region",
            "Region",
            210,
            "SyncRegion",
        ),
        "bb1a2fc78874414e96c5": slicer(
            342, SLICER_Y, 200, 170, SLICER_H, "Territory", "Country", "Country", 220
        ),
        # KPI multi-row cards (value + YoY in one tile)
        "9b36a963a3c147cd84fe": kpi_card(
            16,
            CONTENT_Y,
            300,
            304,
            100,
            "Revenue",
            "Revenue YoY Pct",
            "Revenue",
            300,
        ),
        "705b9e0ffb8b4c29b059": kpi_card(
            328,
            CONTENT_Y,
            300,
            304,
            100,
            "Gross Profit",
            "Gross Profit YoY Pct",
            "Gross Profit",
            310,
        ),
        "cbea4a6095614b7087b0": kpi_card(
            640,
            CONTENT_Y,
            300,
            304,
            100,
            "Net Profit",
            "Net Profit YoY Pct",
            "Net Profit",
            320,
        ),
        "324d98ec72a4479c91b0": kpi_card(
            952,
            CONTENT_Y,
            300,
            312,
            100,
            "Cash Balance",
            "Cash Balance YoY Pct",
            "Cash Balance",
            330,
        ),
        # Mid charts
        "8bb08e82e5bb4249a694": line_chart(
            16,
            228,
            400,
            620,
            220,
            [col("Calendar", "MonthYear")],
            [meas("_Measures", "Revenue"), meas("_Measures", "Net Profit")],
            "Revenue & Net Profit Trend",
            400,
            colors=[
                ("_Measures.Revenue", TEAL),
                ("_Measures.Net Profit", SKY),
            ],
        ),
        "70575c92d77a48bd820e": clustered_bar(
            648,
            228,
            400,
            616,
            220,
            [col("Territory", "Country")],
            [meas("_Measures", "Revenue")],
            "Revenue by Territory",
            410,
            sort_measure=("_Measures", "Revenue"),
            color=TEAL,
        ),
        # Bottom
        "75bff366584041b5b741": clustered_bar(
            16,
            460,
            400,
            520,
            244,
            [col("Chart of Accounts", "SubAccount")],
            [meas("_Measures", "Expense Abs by Account")],
            "Top Expense Drivers",
            420,
            sort_measure=("_Measures", "Expense Abs by Account"),
            color=CRIMSON,
            top_n=(
                "Chart of Accounts",
                "SubAccount",
                "_Measures",
                "Expense Abs by Account",
                8,
            ),
        ),
        "650f004ab1da408b8561": line_chart(
            548,
            460,
            400,
            360,
            244,
            [col("Calendar", "MonthYear")],
            [
                meas("_Measures", "Gross Margin Pct", "Gross Margin %"),
                meas("_Measures", "Net Margin Pct", "Net Margin %"),
            ],
            "Margin % Trend",
            430,
            colors=[
                ("_Measures.Gross Margin Pct", TEAL),
                ("_Measures.Net Margin Pct", ACCENT),
            ],
        ),
        "78a00d37ba264ee3b9a9": table_ex(
            920,
            460,
            400,
            344,
            244,
            [
                col("Territory", "Region"),
                col("Territory", "Country"),
                meas("_Measures", "Revenue"),
                meas("_Measures", "Net Margin Pct", "Net Margin %"),
            ],
            "Territory Snapshot",
            440,
        ),
    }
    # Remove Date sort from territory snapshot table (no GL[Date])
    visuals["78a00d37ba264ee3b9a9"]["visual"]["query"].pop("sortDefinition", None)
    for name, payload in visuals.items():
        write_visual(page, name, payload)


def build_income() -> None:
    page = "page_income_stmt"
    clear_visuals(page)
    update_page(
        page,
        "Income Statement",
        filters=[
            categorical_filter(
                "Chart of Accounts",
                "Report",
                "Profit and Loss",
                "filt_pnl_report",
            )
        ],
        interactions=[
            {
                "source": "af68f0e9a1c54390bf0b",
                "target": "3285590e6d0449848708",
                "type": "NoFilter",
            }
        ],
    )
    visuals = {
        "7044f58e8bf9488cbe08": shape_rect(0, 0, 0, 1280, BANNER_H, NAVY, 0),
        "586892e9113c400eaae8": textbox(
            16, 8, 100, 420, 28, "Income Statement", 20, "#FFFFFF", 100
        ),
        "5a59cc34e7814dd09ee1": slicer(
            16, SLICER_Y, 200, 140, SLICER_H, "Calendar", "Year", "Year", 200, "SyncYear"
        ),
        "2d6b9511269340538b0c": slicer(
            164,
            SLICER_Y,
            200,
            160,
            SLICER_H,
            "Calendar",
            "QuarterLabel",
            "Quarter",
            210,
        ),
        "2fced3af559547b49e8d": slicer(
            332,
            SLICER_Y,
            200,
            170,
            SLICER_H,
            "Territory",
            "Region",
            "Region",
            220,
            "SyncRegion",
        ),
        # Margin KPI strip on its own row (avoids slicer/value clipping)
        "a26e98455f4c4a8cba12": plain_card(
            16,
            CONTENT_Y,
            300,
            408,
            72,
            "Gross Margin Pct",
            "Gross Margin %",
            230,
            units="0D",
            font="18D",
        ),
        "cceab59da2b6483b80f0": plain_card(
            436,
            CONTENT_Y,
            300,
            408,
            72,
            "Operating Margin Pct",
            "Operating Margin % / EBIT",
            240,
            units="0D",
            font="18D",
        ),
        "b3782fee5c70482cb8c1": plain_card(
            856,
            CONTENT_Y,
            300,
            408,
            72,
            "Net Margin Pct",
            "Net Margin %",
            250,
            units="0D",
            font="18D",
        ),
        "3285590e6d0449848708": matrix(
            16,
            200,
            300,
            700,
            504,
            [
                col("Chart of Accounts", "Class"),
                col("Chart of Accounts", "SubClass"),
                col("Chart of Accounts", "Account"),
                col("Chart of Accounts", "SubAccount"),
            ],
            [
                meas("_Measures", "Actuals", "Actual"),
                meas("_Measures", "PY Amount", "PY"),
                meas("_Measures", "YoY Variance", "YoY $"),
                meas("_Measures", "Pct of Revenue", "% Rev"),
            ],
            "P&L Hierarchy — Actual / PY / YoY / % of Revenue",
            300,
        ),
        "af68f0e9a1c54390bf0b": waterfall(
            728,
            200,
            300,
            536,
            280,
            [col("PnL_Bridge", "Step")],
            [meas("_Measures", "PnL Bridge Amount")],
            "Revenue → Net Profit Bridge",
            310,
        ),
        "75bff366584041b5b742": line_chart(
            728,
            492,
            400,
            536,
            212,
            [col("Calendar", "MonthYear")],
            [
                meas("_Measures", "Gross Margin Pct", "Gross Margin %"),
                meas("_Measures", "Operating Margin Pct", "Operating Margin %"),
                meas("_Measures", "Net Margin Pct", "Net Margin %"),
            ],
            "Gross / Operating / Net Margin %",
            320,
            colors=[
                ("_Measures.Gross Margin Pct", TEAL),
                ("_Measures.Operating Margin Pct", AMBER),
                ("_Measures.Net Margin Pct", ACCENT),
            ],
        ),
    }
    # Fix value axis units for % chart (not millions)
    visuals["75bff366584041b5b742"]["visual"]["objects"]["valueAxis"][0]["properties"][
        "labelDisplayUnits"
    ] = lit("1D")
    for name, payload in visuals.items():
        write_visual(page, name, payload)


def build_bs_cf() -> None:
    page = "page_bs_cf"
    clear_visuals(page)
    update_page(page, "Balance Sheet & Cash Flow")
    bs_filter = {
        "filters": [
            categorical_filter(
                "Chart of Accounts",
                "Report",
                "Balance Sheet",
                "filt_bs_report",
            )
        ]
    }
    visuals = {
        "4aa5784dade3460697fb": shape_rect(0, 0, 0, 1280, BANNER_H, NAVY, 0),
        "9a7dd50051274843ac54": textbox(
            16, 8, 100, 520, 28, "Balance Sheet & Cash Flow", 20, "#FFFFFF", 100
        ),
        "963f1f0dc03f422ab0d0": slicer(
            16, SLICER_Y, 200, 140, SLICER_H, "Calendar", "Year", "Year", 200, "SyncYear"
        ),
        "5596da8886934f379761": slicer(
            164, SLICER_Y, 200, 150, SLICER_H, "Calendar", "Month", "Month", 210
        ),
        "727e924cbc6348d5a3cc": slicer(
            322,
            SLICER_Y,
            200,
            170,
            SLICER_H,
            "Territory",
            "Region",
            "Region",
            220,
            "SyncRegion",
        ),
        # KPI strip — Assets and L&E kept as separate balancing sides
        "cc090f74c991499bb8ff": plain_card(
            16, CONTENT_Y, 300, 200, 88, "Total Assets", "Total Assets", 300
        ),
        "74c896e0c6ca4fd586fb": plain_card(
            224,
            CONTENT_Y,
            300,
            200,
            88,
            "Liabilities And Equity",
            "Liabilities & Equity",
            310,
        ),
        "ce35039a4d9c4429ba72": plain_card(
            432, CONTENT_Y, 300, 160, 88, "Total Liabilities", "Liabilities", 320
        ),
        "87cbf7ec15d14203bacd": plain_card(
            600, CONTENT_Y, 300, 160, 88, "Total Equity", "Equity", 330
        ),
        "3a99212535a940c881eb": plain_card(
            768, CONTENT_Y, 300, 160, 88, "Cash Balance", "Cash", 340
        ),
        "0126667cb4cb4b35b4a0": plain_card(
            936, CONTENT_Y, 300, 160, 88, "Working Capital", "Working Capital", 350
        ),
        "0126667cb4cb4b35b4a1": plain_card(
            1104,
            CONTENT_Y,
            300,
            160,
            88,
            "Balance Check",
            "Assets − L&E",
            360,
            units="1D",
            font="14D",
        ),
        # BS matrix + side-by-side capital structure (NOT a summing donut)
        "0126667cb4cb4b35b49e": matrix(
            16,
            216,
            300,
            620,
            248,
            [
                col("Chart of Accounts", "Class"),
                col("Chart of Accounts", "SubClass2"),
                col("Chart of Accounts", "Account"),
                col("Chart of Accounts", "SubAccount"),
            ],
            [meas("_Measures", "BS Cumulative Balance", "Balance")],
            "Balance Sheet (Cumulative)",
            400,
            filter_cfg=bs_filter,
        ),
        "6e20d95aced8415194e7": clustered_column(
            648,
            216,
            300,
            308,
            248,
            [],
            [
                meas("_Measures", "Total Assets", "Total Assets"),
                meas("_Measures", "Liabilities And Equity", "L&E"),
            ],
            "Assets vs Liabilities & Equity",
            410,
            colors=[
                ("_Measures.Total Assets", TEAL),
                ("_Measures.Liabilities And Equity", AMBER),
            ],
        ),
        "6e20d95aced8415194e8": clustered_column(
            968,
            216,
            300,
            296,
            248,
            [],
            [
                meas("_Measures", "Current Assets", "Current Assets"),
                meas("_Measures", "Non Current Assets", "Non-Current Assets"),
                meas("_Measures", "Current Liabilities", "Current Liab."),
                meas("_Measures", "Long Term Liabilities", "LT Liabilities"),
            ],
            "Liquidity & Capital Structure",
            420,
        ),
        # CF movement summary (not a summing donut) + full statement + SoCE
        "ee134ebacba94ca18910": clustered_column(
            16,
            476,
            300,
            300,
            228,
            [],
            [
                meas("_Measures", "Operating Cash Flow", "Operating"),
                meas("_Measures", "Investing Cash Flow", "Investing"),
                meas("_Measures", "Financing Cash Flow", "Financing"),
                meas("_Measures", "Net Cash Flow", "Net CF"),
            ],
            "Cash Flow by Section",
            500,
            colors=[
                ("_Measures.Operating Cash Flow", TEAL),
                ("_Measures.Investing Cash Flow", AMBER),
                ("_Measures.Financing Cash Flow", SKY),
                ("_Measures.Net Cash Flow", ACCENT),
            ],
        ),
        "ee134ebacba94ca18907": matrix(
            328,
            476,
            300,
            460,
            228,
            [
                col("CashFlow_St", "CF_Section", "Section"),
                col("CashFlow_St", "Type"),
                col("CashFlow_St", "Subtype"),
            ],
            [meas("_Measures", "Cash Flow Amount", "Amount")],
            "Cash Flow Statement",
            540,
        ),
        "ec417fce44424ea49723": matrix(
            800,
            476,
            300,
            464,
            228,
            [
                col("SoCE_St", "Type"),
                col("SoCE_St", "Account"),
            ],
            [meas("_Measures", "SoCE Amount", "Amount")],
            "Statement of Changes in Equity",
            550,
        ),
    }
    for name, payload in visuals.items():
        write_visual(page, name, payload)


def build_gl_audit() -> None:
    page = "page_gl_audit"
    clear_visuals(page)
    update_page(page, "GL Audit")
    visuals = {
        "d3d63676ba894e6a9614": shape_rect(0, 0, 0, 1280, BANNER_H, NAVY, 0),
        "dee8defe01b346dba384": textbox(
            16, 8, 100, 320, 28, "GL Audit", 20, "#FFFFFF", 100
        ),
        "935b6a048b424129bd13": slicer(
            16, SLICER_Y, 200, 120, SLICER_H, "Calendar", "Year", "Year", 200, "SyncYear"
        ),
        "0cc35f6d3d2f4b19ab86": slicer(
            144, SLICER_Y, 200, 130, SLICER_H, "Calendar", "Month", "Month", 210
        ),
        "15f684ed5d4a4ed5be74": slicer(
            282,
            SLICER_Y,
            200,
            140,
            SLICER_H,
            "Territory",
            "Region",
            "Region",
            220,
            "SyncRegion",
        ),
        "6d63444fab914eec96d3": slicer(
            430, SLICER_Y, 200, 150, SLICER_H, "Territory", "Country", "Country", 230
        ),
        "eb4f715e4cb24d26a6eb": slicer(
            588,
            SLICER_Y,
            200,
            170,
            SLICER_H,
            "Chart of Accounts",
            "Class",
            "Class",
            240,
        ),
        "c1b6383fae0e437fb196": slicer(
            766,
            SLICER_Y,
            200,
            190,
            SLICER_H,
            "Chart of Accounts",
            "Account",
            "Account",
            250,
        ),
        "c1b6383fae0e437fb197": slicer(
            964, SLICER_Y, 200, 300, SLICER_H, "GL", "Details", "Details", 260
        ),
        "db502d24b1f542f58499": plain_card(
            16,
            CONTENT_Y,
            300,
            240,
            80,
            "Transaction Count",
            "Transactions",
            300,
            units="1D",
            font="18D",
        ),
        "72938437d980440eb561": plain_card(
            264,
            CONTENT_Y,
            300,
            240,
            80,
            "Journal Count",
            "Journals",
            310,
            units="1D",
            font="18D",
        ),
        "2a38743cc4c14ab3a079": plain_card(
            512, CONTENT_Y, 300, 248, 80, "Debit Amount", "Debits", 320, font="16D"
        ),
        "c7c6630ea1f348bcb259": plain_card(
            768, CONTENT_Y, 300, 248, 80, "Credit Amount", "Credits", 330, font="16D"
        ),
        "e8b19c4a4ff14b7cbcd1": plain_card(
            1024, CONTENT_Y, 300, 240, 80, "Total Amount", "Net (should ≈ 0)", 340, font="16D"
        ),
        "c655f1782da24055bcc9": table_ex(
            16,
            208,
            300,
            1248,
            496,
            [
                col("GL", "EntryNo", "Entry #"),
                col("GL", "JournalKey", "Journal"),
                col("GL", "Date"),
                col("Territory", "Region"),
                col("Territory", "Country"),
                col("Chart of Accounts", "Class"),
                col("Chart of Accounts", "Account"),
                col("Chart of Accounts", "SubAccount", "Sub-Account"),
                col("GL", "Details"),
                col("GL", "Amount"),
            ],
            "GL Transaction Detail",
            400,
        ),
    }
    for name, payload in visuals.items():
        write_visual(page, name, payload)


def update_pages_meta() -> None:
    meta = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [
            "page_exec_summary",
            "page_income_stmt",
            "page_bs_cf",
            "page_gl_audit",
        ],
        "activePageName": "page_exec_summary",
    }
    (REPORT / "pages.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main() -> None:
    build_exec()
    build_income()
    build_bs_cf()
    build_gl_audit()
    update_pages_meta()
    count = sum(1 for _ in REPORT.rglob("visual.json"))
    print(f"Generated {count} visual.json files across 4 pages")


if __name__ == "__main__":
    main()
