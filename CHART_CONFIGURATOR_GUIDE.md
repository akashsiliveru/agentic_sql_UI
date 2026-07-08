# Chart Axis Configurator - Implementation Guide

## Overview

This feature adds an interactive chart axis configurator to every chart in the dashboard, allowing users to explore data by temporarily hovering over different axis options and permanently selecting them with clicks.

## Features

### 1. **Configure Icon** (⚙)
- Appears on hover in the top-right corner of each chart card
- Only visible when hovering over the chart
- Clicking opens/closes the configurator popover

### 2. **Live Preview on Hover**
- Hovering over a field in the configurator temporarily changes the chart axis
- The preview is instant, no backend call required
- Moving the mouse away restores the previous selection
- Creates an intuitive exploration experience

### 3. **Permanent Selection**
- Clicking a field permanently sets that axis
- The confirmed selection is persisted in component state
- Future previews return to this confirmed selection on mouse leave

### 4. **State Management**
Each chart maintains two configurations:
- `confirmedConfig`: The user's selected axes (or backend defaults)
- `previewConfig`: Temporary axes while hovering

### 5. **Reusable Implementation**
Works for all chart types:
- Bar Chart
- Horizontal Bar Chart
- Line Chart
- Pie Chart (using name/value instead of x/y)
- Area Chart (when added)
- Scatter Chart (when added)

## Backend Requirements

Your backend should return the `available_fields` metadata in the UI plan component:

```json
{
  "type": "bar_chart",
  "title": "Outstanding Amount by Customer",
  "x": "customer_name",
  "y": "outstanding_amount",
  "available_fields": {
    "dimensions": [
      "customer_name",
      "supplier_name",
      "status",
      "invoice_number"
    ],
    "measures": [
      "outstanding_amount",
      "tax_amount",
      "discount",
      "total_amount"
    ]
  }
}
```

### Field Categories

- **dimensions**: Categorical fields (dimensions) suitable for X-axis
  - Customer, Supplier, Status, Invoice Number, etc.
  
- **measures**: Numerical fields (measures) suitable for Y-axis (or value in Pie)
  - Outstanding Amount, Tax Amount, Discount, Total Amount, etc.

## Component Architecture

### `ChartConfigurator.tsx`
- Main configurator popover component
- Displays X and Y axis options
- Handles hover preview and click selection
- Manages state transitions between preview and confirmed

### `ChartConfiguratorIcon.tsx`
- Small SVG icon button (⚙)
- Shows/hides on chart hover
- Toggles configurator popover

### Updated Chart Components
- `OpenUIBarChart`
- `OpenUIHorizontalBarChart`
- `OpenUILineChart`
- `OpenUIPieChart`

Each chart now:
1. Maintains `confirmedX/Y` and `previewX/Y` states
2. Displays the configurator icon on hover
3. Renders the chart using `display` values (preview or confirmed)
4. Passes state callbacks to the configurator

### `OpenUIRenderer.tsx`
- Updated to pass `availableFields` to chart components

## CSS Classes

### `.chart-panel`
- Applied to chart sections
- Enables hover state detection

### `.chart-configurator-trigger`
- The configure icon button
- Hidden by default, visible on chart hover
- Shows active state when configurator is open

### `.chart-configurator-popover`
- The popover container
- Fixed positioning (attached near icon)
- Includes animation on open

### `.field-item`
- Individual field in the selector
- States: default, hover, preview, selected

## Styling Features

- **Smooth animations**: Fields fade and scale on preview
- **Visual feedback**: Selected fields show checkmark
- **Hover effects**: Clear visual indication of what will happen
- **Accessibility**: Full keyboard support, ARIA labels
- **Responsive**: Max-width and scrollable for many fields
- **Dark mode ready**: CSS custom properties for theming

## Usage Example

### From Backend (Python)

```python
# When generating UI plan
component = {
    "type": "bar_chart",
    "title": "Sales by Category",
    "x": "category",
    "y": "total_sales",
    "available_fields": {
        "dimensions": available_dimensions,  # ['category', 'region', 'quarter']
        "measures": available_measures,      # ['total_sales', 'qty', 'avg_price']
    }
}
```

### From Frontend (React)

Charts automatically show configurator if `availableFields` is provided. No additional code needed beyond what's already implemented.

## User Flow

1. **Default**: Chart renders with backend-specified axes
2. **Hover Chart**: Configure icon appears
3. **Click Icon**: Configurator popover opens
4. **Hover Field**: Chart temporarily shows preview with that axis
5. **Click Field**: Becomes permanent selection
6. **Mouse Leave Field**: Returns to previous confirmed selection
7. **Click Outside**: Closes configurator

## Data Flow

```
Backend
  ↓
QueryResponse (includes available_fields)
  ↓
OpenUIRenderer (passes to chart)
  ↓
Chart Component (manages state)
  ↓
ChartConfigurator (handles interactions)
  ↓
Chart Re-render (with new dataKey)
```

## No Backend Impact

- Only uses existing data from the SQL query
- No new SQL queries executed
- No state persisted on backend
- Chart axes can change freely without side effects

## Performance Considerations

- State updates are local to each chart
- No global state management needed
- Minimal re-renders (only chart data binding changes)
- Popover uses fixed positioning (no DOM reflow impact)
- CSS transitions on preview changes for smooth UX

## Testing

### Manual Testing Checklist

- [ ] Chart loads with backend defaults
- [ ] Configure icon only appears on chart hover
- [ ] Icon toggles configurator open/closed
- [ ] Hovering field shows preview instantly
- [ ] Mouse leave restores previous selection
- [ ] Clicking field makes permanent selection
- [ ] Multiple fields can be tried without losing current selection
- [ ] Clicking outside closes popover
- [ ] Keyboard navigation works (Tab, Enter)
- [ ] Works for all chart types
- [ ] No console errors

### Browser DevTools

- Monitor React component re-renders (should be minimal)
- Check network tab (no extra API calls)
- Verify CSS animations are smooth

## Future Enhancements

- Persist user's last selections in localStorage
- Export configurator selections
- Add "Reset to Default" button
- Support for additional chart types
- Keyboard shortcuts for axis selection
- Undo/Redo for axis changes
