# Dialog and Wizard Context Implementation

## Overview

This document describes the implementation of required field visual indicators in dialog and wizard contexts for the Enhanced Required Fields module.

## Implementation Details

### 1. Context Detection

The module now includes a `_detectFormContext()` method that identifies when a form is rendered in:

- **Dialog/Modal contexts**: Detected by checking for parent elements with classes `.modal`, `.o_dialog`, or `.o_technical_modal`
- **Wizard contexts**: Detected by checking for parent elements with classes `.o_act_window`, `.o_wizard`, `.o_form_wizard`, or the presence of wizard-specific buttons

```javascript
_detectFormContext() {
    const context = {
        isDialog: false,
        isWizard: false,
        isModal: false
    };
    
    // Check if form is inside a dialog
    const dialogParent = this.el.closest('.modal, .o_dialog, .o_technical_modal');
    if (dialogParent) {
        context.isDialog = true;
        context.isModal = true;
    }
    
    // Check if form is part of a wizard
    const wizardParent = this.el.closest('.o_act_window, .o_wizard, .o_form_wizard');
    if (wizardParent) {
        context.isWizard = true;
    }
    
    return context;
}
```

### 2. FormRenderer Patching

The `FormRenderer` is patched to handle dialog and wizard contexts:

#### _renderView Method
- Called when any form is rendered (regular, dialog, or wizard)
- Automatically applies visual indicators after rendering
- Works seamlessly in all contexts

#### update Method (NEW)
- Handles form updates, particularly important for wizard step changes
- Detects when form content changes (different record, model, or architecture)
- Reapplies visual indicators when wizard steps change

```javascript
async update(nextProps) {
    const result = await this._super(...arguments);
    
    // Check if the form content has changed (e.g., wizard step change)
    if (this._hasFormContentChanged(nextProps)) {
        await this._enhanceRequiredFields();
    }
    
    return result;
}
```

### 3. Visual Indicator Application

The `_applyVisualIndicators()` method has been enhanced to:

- Accept a `context` parameter with dialog/wizard information
- Add context-specific CSS classes:
  - `.o_required_field_dialog` for forms in dialogs
  - `.o_required_field_wizard` for forms in wizards
- Search for fields within the current form element only (important for dialogs)
- Handle additional field container structures found in dialogs

### 4. Wizard-Specific Handling

A new `_handleWizardFields()` method specifically handles wizard contexts:

- Searches for wizard step containers (`.o_wizard_step`, `.o_form_sheet`, `.modal-body`)
- Applies visual indicators to fields in all wizard steps
- Ensures indicators persist across step transitions

### 5. Dynamic Content Handling

The `MutationObserver` has been enhanced to detect:

- Wizard step changes (when new steps are added to the DOM)
- Tab/step activation changes (when wizard steps become active/inactive)
- Dynamic field additions in wizard contexts

```javascript
_processMutations(mutations, config) {
    // ... existing code ...
    
    // Check for wizard step changes
    const hasWizardStepChange = 
        Array.from(mutation.addedNodes).some(node => 
            node.nodeType === Node.ELEMENT_NODE && 
            (node.classList?.contains('o_wizard_step') || 
             node.classList?.contains('modal-body'))
        );
    
    if (hasWizardStepChange) {
        shouldReapply = true;
    }
}
```

### 6. CSS Styling

Comprehensive CSS styles have been added for dialog and wizard contexts:

#### Dialog Styles
```css
/* Ensure required field indicators work in dialogs */
.modal .o_form_view .o_required_field,
.o_dialog .o_form_view .o_required_field {
    transition: all 0.2s ease-in-out;
}
```

#### Wizard Styles
```css
/* Wizard step containers */
.o_wizard_step .o_required_field,
.modal-body .o_required_field_wizard {
    position: relative;
}

/* Handle wizard step transitions */
.o_wizard_step.active .o_required_field {
    opacity: 1;
}

.o_wizard_step:not(.active) .o_required_field {
    opacity: 0.7;
}
```

#### Combined Context
```css
/* When wizard is inside a dialog (common pattern) */
.modal .o_wizard .o_required_field,
.o_dialog .o_form_wizard .o_required_field {
    margin: 4px 0;
}
```

## Testing

### Manual Testing Steps

1. **Dialog Context Testing**:
   - Open any form in a dialog (e.g., quick create)
   - Verify visual indicators appear on required fields
   - Test all three style modes (asterisk, border, background)
   - Verify indicators remain visible when dialog is scrolled

2. **Wizard Context Testing**:
   - Open a multi-step wizard
   - Verify indicators appear on required fields in the first step
   - Navigate to the next wizard step
   - Verify indicators are reapplied to fields in the new step
   - Navigate back and forth between steps
   - Verify indicators persist correctly

3. **Wizard-in-Dialog Testing**:
   - Open a wizard that appears in a dialog
   - Verify indicators work correctly in this combined context
   - Test step transitions within the dialog
   - Verify no visual glitches or layout issues

### Automated Testing

Run the test script:
```bash
python test_dialog_wizard_enhancement.py
```

This script verifies:
- Module installation status
- Configuration parameters
- Provides manual testing instructions

## Technical Considerations

### Performance
- Context detection is lightweight (simple DOM queries)
- No additional RPC calls required
- Mutation observer efficiently handles dynamic content
- Debouncing prevents excessive reapplication

### Compatibility
- Works with Odoo's standard dialog system
- Compatible with third-party wizard implementations
- No modifications to Odoo core required
- Uses standard Odoo patching mechanism

### Edge Cases Handled
- Forms that switch between dialog and regular view
- Wizards with dynamically loaded steps
- Nested dialogs (dialog within dialog)
- Wizards with conditional field visibility
- Forms with tabs inside wizard steps

## Requirements Satisfied

This implementation satisfies **Requirement 6.5**:

> WHEN a form is displayed in a dialog or wizard, THE Enhanced Required Fields Module SHALL apply visual indicators to required fields within the dialog

Specifically:
- ✅ Forms in dialogs show visual indicators
- ✅ Forms in wizards show visual indicators
- ✅ Wizard step changes trigger indicator reapplication
- ✅ Visual indicators work correctly in all three style modes
- ✅ No performance degradation in dialog/wizard contexts

## Future Enhancements

Potential improvements for dialog/wizard support:

1. **Wizard Progress Indicator**: Show completion percentage based on required fields filled
2. **Step Validation**: Prevent wizard step advancement if required fields are empty
3. **Dialog-Specific Styles**: Allow different visual styles for dialogs vs. regular forms
4. **Wizard Step Preview**: Show which steps have unfilled required fields
5. **Accessibility**: Enhanced ARIA labels for required fields in wizards

## Troubleshooting

### Indicators Not Appearing in Dialogs
- Check browser console for errors
- Verify module is enabled in configuration
- Ensure dialog has proper Odoo classes (`.modal`, `.o_dialog`)
- Clear browser cache and session storage

### Indicators Not Updating on Wizard Steps
- Verify MutationObserver is active (check console)
- Ensure wizard uses standard Odoo structure
- Check if model is in exclusion list
- Test with debounce delay increased (if very fast transitions)

### Performance Issues in Wizards
- Reduce mutation observer sensitivity
- Increase debounce delay
- Check for excessive DOM queries in console
- Verify cache is working (check session storage)

## Conclusion

The dialog and wizard context implementation provides seamless visual indicator support across all form rendering contexts in Odoo. The implementation is robust, performant, and maintains compatibility with Odoo's standard patterns while handling edge cases gracefully.
