// Testing Guide for Chart Axis Configurator

## Manual Testing

### Test 1: Icon Visibility
**Objective**: Verify configure icon appears on chart hover

1. Load the dashboard with a chart
2. The configure icon should NOT be visible initially
3. Hover over the chart card
4. The ⚙ icon should appear in the top-right corner
5. Move mouse away from chart
6. Icon should disappear

**Expected Result**: ✓ Icon appears/disappears on hover


### Test 2: Configurator Open/Close
**Objective**: Verify clicking icon toggles the configurator

1. Hover over a chart
2. Click the ⚙ icon
3. A popover should appear with X Axis and Y Axis options
4. Click the icon again
5. Popover should close

**Expected Result**: ✓ Configurator toggles on icon click


### Test 3: Live Preview on Hover
**Objective**: Verify chart updates instantly when hovering over field names

1. Open the configurator
2. Note the current X Axis field name (e.g., "customer_name")
3. Move your mouse to hover over a different dimension (e.g., "supplier_name")
4. The chart should immediately update to show "supplier_name" on the X axis
5. Move mouse away from that field
6. Chart should return to the previous selection ("customer_name")

**Expected Result**: ✓ Chart updates on hover, restores on mouse leave


### Test 4: Permanent Selection
**Objective**: Verify clicking a field makes a permanent selection

1. Open the configurator
2. Note the current selection (highlighted/checked)
3. Click on a different field (e.g., "status")
4. The field should now show as selected (highlighted, has checkmark)
5. Move your mouse to hover over another field
6. Chart shows preview of that field
7. Move mouse away
8. Chart returns to "status" (the permanent selection), not the original

**Expected Result**: ✓ Click makes permanent selection; previews return to that selection


### Test 5: Both X and Y Axes
**Objective**: Verify X and Y axis can be configured independently

1. Open the configurator
2. Click a different X axis field (dimension)
3. Verify checkmark appears next to it
4. Click a different Y axis field (measure)
5. Verify checkmark appears next to it
6. Chart should now show both new selections

**Expected Result**: ✓ X and Y can be changed independently


### Test 6: Close on Outside Click
**Objective**: Verify clicking outside the popover closes it

1. Open the configurator
2. Click somewhere on the page outside the popover (but still on the page)
3. Popover should close

**Expected Result**: ✓ Popover closes when clicking outside


### Test 7: No Backend Calls
**Objective**: Verify no new SQL queries when changing axes

1. Open browser DevTools Network tab
2. Open the configurator and click various fields
3. Watch the Network tab
4. Should see NO new /query API calls
5. Only the initial query that loaded the data should be visible

**Expected Result**: ✓ No network requests while configuring


### Test 8: Multiple Charts
**Objective**: Verify each chart's configuration is independent

1. Load a dashboard with multiple charts
2. Configure the first chart's axes
3. Open the configurator for the second chart
4. The second chart should show different field options
5. Change the second chart's axes
6. Verify the first chart's axes didn't change

**Expected Result**: ✓ Each chart maintains independent configuration


### Test 9: Keyboard Navigation
**Objective**: Verify keyboard support for accessibility

1. Open the configurator
2. Press Tab to navigate between fields
3. Press Enter on a field to select it
4. Verify it becomes highlighted/checked

**Expected Result**: ✓ Tab and Enter work for keyboard navigation


### Test 10: Different Chart Types
**Objective**: Verify configurator works for all chart types

Test for each chart type:
- [ ] Bar Chart
- [ ] Horizontal Bar Chart
- [ ] Line Chart
- [ ] Pie Chart

For each:
1. Verify icon appears on hover
2. Verify configurator opens
3. Verify preview works on hover
4. Verify permanent selection works

**Expected Result**: ✓ All chart types work with configurator


### Test 11: Pie Chart Labels
**Objective**: Pie chart uses "name" and "value" instead of "x" and "y"

1. Open a pie chart's configurator
2. Verify there are dimension options and measure options
3. Click a different dimension
4. Chart should show updated labels
5. Click a different measure
6. Chart should show updated values

**Expected Result**: ✓ Pie chart configurator works with name/value


### Test 12: Empty or No Available Fields
**Objective**: Verify charts without available_fields don't show configurator

1. Check a chart that doesn't have available_fields in the backend response
2. Hover over it
3. No configure icon should appear

**Expected Result**: ✓ Charts without metadata don't show configurator


### Test 13: Missing Data Keys
**Objective**: Verify chart handles missing data keys gracefully

1. Try to configure a chart to use fields not in the data
2. Chart should either show empty or handle gracefully
3. No errors in console

**Expected Result**: ✓ Graceful handling of invalid configurations


### Test 14: Scroll in Field List
**Objective**: Verify scrolling works if field list is large

1. If there are many fields, the popover should be scrollable
2. Scroll up and down
3. Should be able to access all fields

**Expected Result**: ✓ Scrollable field list


### Test 15: Chart Data Accuracy
**Objective**: Verify chart still shows correct data values

1. Configure a chart to show different axes
2. Verify the axis labels match the data
3. Verify data values are still accurate
4. Verify tooltips still work

**Expected Result**: ✓ Chart data is accurate after axis change


## Automated Testing (Suggested)

```typescript
// Example Vitest/Playwright test
describe("Chart Axis Configurator", () => {
  test("icon appears on chart hover", async ({ page }) => {
    // Load dashboard
    // Hover over chart
    // Assert icon is visible
  });

  test("live preview updates chart on field hover", async ({ page }) => {
    // Open configurator
    // Hover over field
    // Assert chart updates
    // Move away
    // Assert chart reverts
  });

  test("clicking field makes permanent selection", async ({ page }) => {
    // Open configurator
    // Click field
    // Assert field is marked as selected
    // Hover over another field
    // Assert chart shows preview
    // Move away
    // Assert chart returns to selected field
  });

  test("no API calls when changing axes", async ({ page }) => {
    // Monitor network requests
    // Open configurator and change fields
    // Assert no new /query requests
  });
});
```

## Performance Checklist

- [ ] Chart re-renders smoothly on preview hover (60fps)
- [ ] No lag when hovering over fields
- [ ] Popover appears instantly
- [ ] No console errors or warnings
- [ ] React DevTools doesn't show excessive re-renders

## Browser Compatibility

Test in:
- [ ] Chrome/Edge (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Mobile Chrome (if applicable)

## Accessibility Checklist

- [ ] Screen reader announces field names
- [ ] Keyboard navigation works (Tab, Enter)
- [ ] Focus indicators are visible
- [ ] Color contrast is sufficient
- [ ] ARIA labels are present

## Troubleshooting

### Icon doesn't appear
- Check if chart has `availableFields` in props
- Verify CSS class `.chart-panel` is applied
- Check if `showConfigurator` prop is true

### Configurator doesn't update chart
- Check browser console for errors
- Verify data has the field names
- Check if `displayX/Y` are being used in chart (not `x/y`)

### Only some fields appear
- Verify `available_fields` is populated in backend response
- Check dimensions vs measures classification
- Ensure no filtering is happening

### Performance issues
- Check if too many charts on one page
- Monitor React re-renders with DevTools
- Verify CSS isn't causing reflows

## Success Criteria

✓ All manual tests pass
✓ No console errors
✓ No network calls while configuring
✓ Smooth 60fps interactions
✓ Works on all supported browsers
✓ Accessible to keyboard and screen readers
