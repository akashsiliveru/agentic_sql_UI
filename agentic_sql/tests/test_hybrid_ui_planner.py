from agentic_sql.agents.metadata.metadata_analyzer import MetadataAnalyzer
from agentic_sql.agents.metadata.category_selector import CategorySelector
from agentic_sql.agents.planners.rule_engine import RuleEngine
from agentic_sql.agents.ui_planner import UIPlanner


def test_hybrid_ui_planner_keeps_expected_output_shape():
    analyzer = MetadataAnalyzer()
    analyzer.analyze(
        ["region", "revenue"],
        [
            {"region": "North", "revenue": 10},
            {"region": "South", "revenue": 20},
        ],
    )

    assert analyzer.get_numeric_columns() == ["revenue"]
    assert analyzer.get_category_columns() == ["region"]

    rule = RuleEngine().predict("show revenue by region")
    assert rule["chart"] == "bar_chart"
    assert rule["confidence"] >= 0.0

    planner = UIPlanner()
    plan = planner.generate(
        "Show revenue by region",
        "SELECT region, revenue FROM sales",
        ["region", "revenue"],
        [{"region": "North", "revenue": 10}],
        "Revenue is growing",
    )

    assert plan["layout"] == "dashboard"
    assert any(component["type"] == "bar_chart" for component in plan["components"])


def test_hybrid_ui_planner_prefers_time_dimension_for_trend_questions():
    planner = UIPlanner()
    plan = planner.generate(
        "Show revenue growth over time",
        "SELECT month, revenue FROM sales",
        ["month", "revenue"],
        [{"month": "2024-01", "revenue": 10}, {"month": "2024-02", "revenue": 20}],
        "Revenue is trending upward",
    )

    chart_components = [component for component in plan["components"] if component["type"] == "line_chart"]
    assert chart_components


def test_category_selector_returns_ranked_business_dimensions():
    selector = CategorySelector()
    result = selector.select(
        "Show monthly revenue by supplier",
        [
            {"name": "supplier", "role": "category"},
            {"name": "posting_month", "role": "time"},
            {"name": "revenue", "role": "measure"},
        ],
    )

    assert result["primary_dimension"] == "supplier"
    assert result["secondary_dimension"] == "posting_month"
    assert result["intent"] == "trend"
    assert result["method"] == "rule_based"
    assert [candidate["name"] for candidate in result["candidates"][:2]] == ["supplier", "posting_month"]


def test_category_selector_uses_business_entity_for_top_customers():
    selector = CategorySelector()
    result = selector.select(
        "Top customers",
        [
            {"name": "customer", "role": "category"},
            {"name": "posting_month", "role": "time"},
        ],
    )

    assert result["primary_dimension"] == "customer"


def test_category_selector_uses_business_entity_for_category_contribution():
    selector = CategorySelector()
    result = selector.select(
        "Revenue contribution by category",
        [
            {"name": "item_group", "role": "category"},
            {"name": "posting_month", "role": "time"},
        ],
    )

    assert result["primary_dimension"] == "item_group"


def test_category_selector_uses_time_for_temporal_only_questions():
    selector = CategorySelector()
    result = selector.select(
        "Revenue trend",
        [
            {"name": "posting_month", "role": "time"},
            {"name": "customer", "role": "category"},
        ],
    )

    assert result["primary_dimension"] == "posting_month"
