# Phase 3: Dashboard & UI - Research

**Researched:** 2026-03-20
**Domain:** Frontend (React, Vite, CSS, Data Visualization)
**Confidence:** HIGH

## Summary

Phase 3 focuses on delivering a high-performance, aesthetically pleasing dashboard for the PortfolioTracker. The research identifies **Vite 8.0** (with its Rust-based Rolldown bundler) and **React 19.2** as the current standard stack for 2026. A modern **Vanilla CSS** approach using CSS Variables and the `light-dark()` function ensures a high-impact "Dark Mode" experience without the overhead of heavy CSS frameworks. For data visualization, **Recharts 3.8.0** remains the industry standard for React, requiring a custom data transformation layer to handle the "Top 10 + Other" requirement efficiently. The UI will utilize the native `<dialog>` element for accessible, low-complexity modals.

**Primary recommendation:** Use a **CSS Grid-based layout** for the sidebar architecture and the **native `<dialog>` element** for the transaction modal, ensuring a lightweight and standard-compliant frontend.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **Framework**: React (Vite) with TypeScript.
- **Styling**: Vanilla CSS (no Tailwind/Bootstrap).
- **Charts**: Recharts library for all data visualizations.
- **Layout**: Sidebar Navigation with a modern, spacious design.
- **Theme**: Dark Mode Default, with high-contrast Green/Red for P&L.
- **Interactions**: Floating Modal for Transactions (non-disruptive).
- **Visualization**: "Top 10 + Other" Donut Chart for asset allocation.
- **Environment**: Use `VITE_API_URL` to connect to FastAPI on `localhost:8000`.

### Claude's Discretion
- **State Management**: Simple React `useState`/`useEffect` (no complex Redux/Zustand).
- **Library Selection**: Choice of utility libraries (e.g., Axios for fetching).
- **CSS Architecture**: Specific grid/flex patterns and color palettes.

### Deferred Ideas (OUT OF SCOPE)
- **Light/Dark Toggle**: Deferred to v1.1.
- **Advanced Filtering**: Date ranges or asset type filters are deferred.
- **Mobile Responsiveness**: Initial focus is desktop-only.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| UI-DASH | Dashboard with summary metrics and Donut chart | Recharts "Top 10 + Other" transformation logic. |
| UI-SIDE | Sidebar navigation (Dashboard, Transactions) | CSS Grid `grid-template-areas` implementation. |
| UI-MODAL | Floating modal for new transactions | Native `<dialog>` element implementation with backdrop. |
| UI-API | Connection to FastAPI backend | `VITE_API_URL` environment configuration and Axios patterns. |
| UI-THEME | Dark mode financial aesthetic | WCAG 2.2 compliant dark palette (Carbon Mint). |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| React | 19.2.4 | UI Library | Industry standard, latest concurrent features. |
| Vite | 8.0.1 | Build Tool | Extremely fast builds via Rust-based Rolldown. |
| TypeScript | 5.9.3 | Type Safety | Required for robust frontend development. |
| Recharts | 3.8.0 | Visualization | Best-in-class React integration for SVG charts. |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|--------------|
| Axios | 1.13.6 | API Client | Preferred over Fetch for interceptors and JSON handling. |
| date-fns | 4.x | Date Utilities | If complex date formatting is needed (otherwise use `Intl`). |
| lucide-react | latest | Iconography | Lightweight, high-quality SVG icons. |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Axios | Native Fetch | Fetch is built-in but requires more boilerplate for error handling and JSON. |
| Lucide | FontAwesome | Lucide is better for tree-shaking and modern SVG patterns. |
| Recharts | Chart.js | Recharts is declarative (React-first); Chart.js is imperative. |

**Installation:**
```bash
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install axios recharts lucide-react
npm install -D vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event jsdom
```

## Architecture Patterns

### Recommended Project Structure
```
frontend/
├── src/
│   ├── api/             # Axios instance and API calls
│   ├── components/
│   │   ├── layout/      # Sidebar, Layout wrapper
│   │   ├── dashboard/   # Summary cards, Charts
│   │   ├── transactions/# List view, Row components
│   │   └── shared/      # Modal, Button, Input (Vanilla CSS)
│   ├── hooks/           # usePortfolio, useTransactions
│   ├── styles/
│   │   ├── variables.css# Colors, spacing
│   │   ├── main.css     # Global resets
│   │   └── components/  # Component-specific CSS
│   ├── types/           # Shared TS interfaces
│   └── App.tsx
└── .env
```

### Pattern 1: CSS Grid Sidebar Layout
**What:** Using `grid-template-areas` to define the high-level layout.
**When to use:** Modern desktop layouts with a fixed sidebar and scrolling main area.
**Example:**
```css
/* Source: MDN / Modern CSS Patterns 2026 */
.app-container {
  display: grid;
  grid-template-areas: 
    "sidebar header"
    "sidebar main";
  grid-template-columns: 260px 1fr;
  grid-template-rows: auto 1fr;
  height: 100vh;
}

.sidebar { 
  grid-area: sidebar; 
  background: var(--bg-sidebar);
  border-right: 1px solid var(--border-color);
}

.main-content { 
  grid-area: main; 
  overflow-y: auto; 
  padding: 2rem;
}
```

### Pattern 2: Recharts "Top 10 + Other" Data Processing
**What:** Transforming the raw API positions into a format suitable for the Donut chart.
**Example:**
```typescript
// Source: Recharts Documentation / Community Patterns
const processAllocationData = (positions: Position[]) => {
  const sorted = [...positions].sort((a, b) => b.market_value - a.market_value);
  const top10 = sorted.slice(0, 10).map(p => ({
    name: p.ticker,
    value: Number(p.market_value)
  }));
  
  const othersValue = sorted.slice(10).reduce((acc, curr) => acc + Number(curr.market_value), 0);
  
  if (othersValue > 0) {
    top10.push({ name: 'Others', value: othersValue });
  }
  return top10;
};
```

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Chart Rendering | Custom SVGs | Recharts | Accessibility, responsive resizing, and tooltip logic are complex. |
| Modal Logic | `div` with z-index | `<dialog>` | Built-in focus trapping, Escape key handling, and "Top Layer" rendering. |
| Icon System | Inline SVGs | Lucide React | Maintainability and consistency. |
| Number Formatting | `.toFixed(2)` | `Intl.NumberFormat` | Handles currencies (ILS/USD) and locales correctly. |

## Common Pitfalls

### Pitfall 1: Manual Focus Trapping in Modals
**What goes wrong:** Screen readers and keyboard users can navigate "behind" the modal.
**How to avoid:** Use `dialog.showModal()` instead of just toggling a visible class on a `div`.

### Pitfall 2: Recharts Performance with Large Datasets
**What goes wrong:** Re-rendering a complex chart on every state change.
**How to avoid:** Use `useMemo` for the data transformation logic and ensure the `data` prop reference only changes when actual data updates.

### Pitfall 3: Environment Variable Leakage
**What goes wrong:** Putting the API URL directly in code.
**How to avoid:** Use `.env` with `VITE_API_URL` and access via `import.meta.env.VITE_API_URL`.

## Code Examples

### Standard Native Modal (`<dialog>`)
```tsx
// Source: Modern CSS / HTML 2026 Standards
const Modal = ({ isOpen, onClose, children }) => {
  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    if (isOpen) dialogRef.current?.showModal();
    else dialogRef.current?.close();
  }, [isOpen]);

  return (
    <dialog ref={dialogRef} onClose={onClose} className="v-modal">
      <div className="modal-content">
        {children}
        <button onClick={onClose}>Close</button>
      </div>
    </dialog>
  );
};
```

### Modern Dark Mode Palette (Carbon Mint)
```css
:root {
  --bg-main: #121212;
  --bg-sidebar: #1e1e1e;
  --bg-card: #242424;
  --text-primary: #e0e0e0;
  --text-secondary: #a0a0a0;
  --accent-mint: #00ffc2;
  --pnl-up: #4caf50;
  --pnl-down: #f44336;
  --border-color: #333333;
  
  color-scheme: dark;
}
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Rollup/esbuild | Rolldown (Vite 8) | 2025/2026 | Faster builds, unified plugin system. |
| Custom Modal Divs | `<dialog>` element | 2023+ (Standardized) | Better accessibility, less JS. |
| `prefers-color-scheme` | `light-dark()` CSS | 2024+ | Simplified theme definition in CSS. |

## Open Questions

1. **Authentication?**
   - What we know: The current backend does not have auth endpoints.
   - What's unclear: If a login screen is needed in this phase.
   - Recommendation: Assume single-user local usage for Phase 3; add auth in v1.1.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | Vitest 3.x + React Testing Library |
| Config file | `frontend/vitest.config.ts` |
| Quick run command | `npm test` |
| Full suite command | `npm run test:coverage` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| UI-DASH | Portfolio metrics and charts render | unit | `vitest dashboard.test.tsx` | ❌ Wave 0 |
| UI-MODAL| Transaction modal opens/closes | integration | `vitest modal.test.tsx` | ❌ Wave 0 |
| UI-API  | Fetches data from backend on mount | integration | `vitest api.test.tsx` | ❌ Wave 0 |

### Wave 0 Gaps
- [ ] `frontend/vitest.setup.ts` — Mock Service Worker (MSW) setup.
- [ ] `frontend/src/api/__mocks__/` — Mock API responses for testing.
- [ ] `npm install` of testing dependencies.

## Sources

### Primary (HIGH confidence)
- [Vite Official Docs](https://vite.dev) - Vite 8 features and Rolldown.
- [React Official Docs](https://react.dev) - React 19 patterns.
- [Recharts Docs](https://recharts.org) - Donut chart and Pie implementation.
- [MDN Web Docs](https://developer.mozilla.org) - `<dialog>` and CSS Grid.

### Secondary (MEDIUM confidence)
- [WebSearch 2026 Design Trends] - Financial dashboard color palettes.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Current 2026 standards.
- Architecture: HIGH - Grid and Dialog are robust standards.
- Pitfalls: MEDIUM - Based on common library friction points.

**Research date:** 2026-03-20
**Valid until:** 2026-09-20 (Stable ecosystem)
