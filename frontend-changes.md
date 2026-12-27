# Frontend Changes: Dark / Light Theme Toggle

## Behavior
- A round sun/moon button sits in the top-right corner. It shows a sun in the dark theme and a moon in the light theme.
- Dark remains the default. The choice is not saved, so a page reload returns to dark.

## `frontend/index.html`
- Added the `#themeToggle` button with two inline SVG icons, placed first in `<body>` so it is first in the tab order.
- Bumped the cache-busting versions of `style.css` (v15) and `script.js` (v13).

## `frontend/style.css`
- Added a `:root[data-theme="light"]` block that overrides the color variables.
- Moved hardcoded colors (source link arrow, code background, welcome shadow, error and success text) into variables so both themes can set them.
- Added `--message-shadow` so assistant bubbles stand out on the light background.
- Added toggle styles: hover and keyboard focus states, and a rotate/fade icon swap.
- Added the `.theme-transition` class for a 0.3s color transition during a switch. Animations are off under `prefers-reduced-motion`.
- Increased the top padding of `.chat-messages` so the button doesn't cover messages at the top.
- Fixed the blockquote border, which referenced an undefined `--primary` variable and so never showed.

## `frontend/script.js`
- Added `toggleTheme()`, which sets `data-theme` on `<html>`, applies the transition class temporarily, and updates the button's `aria-label` and tooltip.

## Accessibility
- Native `<button>`, so Tab, Enter and Space work.
- The label names the action ("Switch to light theme" / "Switch to dark theme"); icons are hidden from screen readers.
