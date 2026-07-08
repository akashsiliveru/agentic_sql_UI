# Backend Integration Guide for Chart Axis Configurator

## Overview

This guide shows how to add `available_fields` metadata to chart components in the UI plan returned by the backend.

## Step 1: Update the UI Planner

In your UI planner (likely `agentic_sql/agents/ui_planner.py` or similar), when creating chart components, include the `available_fields` metadata:

### Before (Current)
```python
chart_component = {
    "type": "bar_chart",
    "title": "Outstanding Amount by Customer",
    "x": "customer_name",
    "y": "outstanding_amount"
}
```

### After (With Metadata)
```python
# Get available fields from query result
available_fields = {
    "dimensions": ["customer_name", "supplier_name", "status", "invoice_number"],
    "measures": ["outstanding_amount", "tax_amount", "discount", "total_amount"]
}

chart_component = {
    "type": "bar_chart",
    "title": "Outstanding Amount by Customer",
    "x": "customer_name",
    "y": "outstanding_amount",
    "available_fields": available_fields
}
```

## Step 2: Extract Fields from Query Result

Create a helper function to extract dimensions (string columns) and measures (numeric columns) from your result set:

```python
def extract_available_fields(rows: list[dict], selected_columns: dict[str, list[str]]) -> dict:
    """
    Extract dimensions and measures from query results.
    
    Args:
        rows: List of result rows from the SQL query
        selected_columns: Dictionary mapping table names to column names
        
    Returns:
        Dictionary with 'dimensions' and 'measures' lists
    """
    if not rows or len(rows) == 0:
        return {"dimensions": [], "measures": []}
    
    first_row = rows[0]
    dimensions = []
    measures = []
    
    for col_name, value in first_row.items():
        # Try to infer type from first row
        if isinstance(value, (int, float)):
            measures.append(col_name)
        else:
            dimensions.append(col_name)
    
    return {
        "dimensions": dimensions,
        "measures": measures
    }
```

## Step 3: Alternative - Use Schema Metadata

If you have better type information from your schema, use that instead:

```python
def extract_available_fields_from_schema(
    selected_columns: dict[str, list[str]], 
    column_metadata: dict[str, dict]
) -> dict:
    """
    Extract dimensions and measures from schema metadata.
    
    Args:
        selected_columns: Dictionary mapping table names to column names
        column_metadata: Dictionary of column info {col_name: {'data_type': 'INT', ...}}
        
    Returns:
        Dictionary with 'dimensions' and 'measures' lists
    """
    dimensions = []
    measures = []
    
    for table_name, cols in selected_columns.items():
        for col_name in cols:
            col_info = column_metadata.get(col_name, {})
            data_type = col_info.get('data_type', '').upper()
            
            # Classify as measure if numeric type
            if any(dt in data_type for dt in ['INT', 'DECIMAL', 'FLOAT', 'DOUBLE']):
                measures.append(col_name)
            else:
                dimensions.append(col_name)
    
    return {
        "dimensions": dimensions,
        "measures": measures
    }
```

## Step 4: Integrate into UI Plan Generation

Update your UI planner to include available_fields for all chart components:

```python
from agentic_sql.agents.ui_planner import UIPlanner

class UIPlanner:
    def generate_ui_plan(self, rows, query_plan, schema_context):
        """Generate UI plan with available fields for configurator."""
        
        # Extract available fields
        available_fields = extract_available_fields(rows, schema_context.selected_columns)
        
        components = []
        
        # For each chart component
        for component in self._plan_charts(rows, query_plan):
            # Add available fields to chart components
            if component.get("type") in [
                "bar_chart",
                "horizontal_bar_chart", 
                "line_chart",
                "pie_chart",
                "area_chart",
                "scatter_chart"
            ]:
                component["available_fields"] = available_fields
            
            components.append(component)
        
        return {
            "layout": "dashboard",
            "title": "Analytics Dashboard",
            "components": components
        }
```

## Step 5: Handle Pie Charts Differently

Pie charts use `name` and `value` instead of `x` and `y`. Still include the same `available_fields`:

```python
pie_component = {
    "type": "pie_chart",
    "title": "Amount by Status",
    "name": "status",           # Dimension
    "value": "outstanding_amt",  # Measure
    "available_fields": {
        "dimensions": ["status", "category", "region"],
        "measures": ["outstanding_amt", "total_sales"]
    }
}
```

## Step 6: Testing

After integration, test with a sample query:

```bash
curl -X POST http://127.0.0.1:8005/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Show outstanding amount by customer",
    "execute": true,
    "max_rows": 100
  }'
```

Look for `available_fields` in the response:

```json
{
  "question": "Show outstanding amount by customer",
  "ui_plan": {
    "components": [
      {
        "type": "bar_chart",
        "title": "Outstanding Amount by Customer",
        "x": "customer_name",
        "y": "outstanding_amount",
        "available_fields": {
          "dimensions": ["customer_name", "supplier_name", "status"],
          "measures": ["outstanding_amount", "tax_amount", "discount"]
        }
      }
    ]
  }
}
```

## Full Example Integration

Here's a complete example that could go in your UI planner:

```python
# agentic_sql/agents/ui_planner.py

from typing import Any, Optional

def extract_field_types(rows: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    """
    Classify columns as dimensions (string-like) or measures (numeric).
    
    Returns:
        Tuple of (dimensions_list, measures_list)
    """
    if not rows:
        return [], []
    
    first_row = rows[0]
    dimensions = []
    measures = []
    
    for col_name, value in first_row.items():
        if isinstance(value, (int, float)):
            measures.append(col_name)
        else:
            dimensions.append(col_name)
    
    return dimensions, measures


class UIPlanner:
    def create_chart_component(self, 
                              chart_type: str,
                              title: str,
                              x_axis: str,
                              y_axis: str,
                              rows: list[dict[str, Any]]) -> dict:
        """Create a chart component with available fields for configurator."""
        
        dimensions, measures = extract_field_types(rows)
        
        component = {
            "type": chart_type,
            "title": title,
            "x": x_axis,
            "y": y_axis,
            "available_fields": {
                "dimensions": dimensions,
                "measures": measures
            }
        }
        
        return component
    
    def create_pie_component(self,
                            title: str,
                            name_field: str,
                            value_field: str,
                            rows: list[dict[str, Any]]) -> dict:
        """Create a pie chart component with available fields."""
        
        dimensions, measures = extract_field_types(rows)
        
        component = {
            "type": "pie_chart",
            "title": title,
            "name": name_field,
            "value": value_field,
            "available_fields": {
                "dimensions": dimensions,
                "measures": measures
            }
        }
        
        return component
```

## Backward Compatibility

The `available_fields` field is optional. If not provided, the frontend will simply not show the configurator button for that chart. Existing charts without this field will continue to work normally.

```python
# Old style still works
component = {
    "type": "bar_chart",
    "title": "Sales",
    "x": "category",
    "y": "total"
    # No available_fields = no configurator
}
```

## Performance Notes

- Field extraction happens once per query result
- No additional database queries needed
- Minimal overhead (~1-2ms for typical result sets)
- Can be cached if needed for repeated queries

## Migration Path

1. **Phase 1**: Start with one chart type (e.g., bar_chart)
2. **Phase 2**: Extend to other chart types
3. **Phase 3**: Add advanced field classification (numeric vs. string types)
4. **Phase 4**: Support field grouping/hierarchies if needed
