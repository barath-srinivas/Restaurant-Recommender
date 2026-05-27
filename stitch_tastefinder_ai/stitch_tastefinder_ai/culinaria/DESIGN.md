---
name: Culinaria
colors:
  surface: '#f9f9f8'
  surface-dim: '#dadad9'
  surface-bright: '#f9f9f8'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f3f4f3'
  surface-container: '#eeeeed'
  surface-container-high: '#e8e8e7'
  surface-container-highest: '#e2e2e2'
  on-surface: '#1a1c1c'
  on-surface-variant: '#5b403f'
  inverse-surface: '#2f3130'
  inverse-on-surface: '#f1f1f0'
  outline: '#8f6f6e'
  outline-variant: '#e4bebc'
  surface-tint: '#bb162c'
  primary: '#b7122a'
  on-primary: '#ffffff'
  primary-container: '#db313f'
  on-primary-container: '#fffbff'
  inverse-primary: '#ffb3b1'
  secondary: '#5f5e5e'
  on-secondary: '#ffffff'
  secondary-container: '#e4e2e1'
  on-secondary-container: '#656464'
  tertiary: '#795600'
  on-tertiary: '#ffffff'
  tertiary-container: '#986d00'
  on-tertiary-container: '#fffbff'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#ffdad8'
  primary-fixed-dim: '#ffb3b1'
  on-primary-fixed: '#410007'
  on-primary-fixed-variant: '#92001c'
  secondary-fixed: '#e4e2e1'
  secondary-fixed-dim: '#c8c6c6'
  on-secondary-fixed: '#1b1c1c'
  on-secondary-fixed-variant: '#474747'
  tertiary-fixed: '#ffdea8'
  tertiary-fixed-dim: '#ffba20'
  on-tertiary-fixed: '#271900'
  on-tertiary-fixed-variant: '#5e4200'
  background: '#f9f9f8'
  on-background: '#1a1c1c'
  surface-variant: '#e2e2e2'
typography:
  display-lg:
    fontFamily: DM Sans
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: DM Sans
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: DM Sans
    fontSize: 24px
    fontWeight: '700'
    lineHeight: 32px
  headline-md:
    fontFamily: DM Sans
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  label-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '600'
    lineHeight: 20px
    letterSpacing: 0.01em
  label-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 8px
  xs: 4px
  sm: 12px
  md: 16px
  lg: 24px
  xl: 32px
  gutter: 16px
  margin-mobile: 16px
  margin-desktop: 48px
---

## Brand & Style

The brand identity focuses on a "food-forward" energy that bridges the gap between a high-utility utility tool and a premium lifestyle publication. The target audience includes urban foodies, casual diners, and culinary explorers who value reliability and visual richness.

The design style is **Corporate / Modern** with a **Tactile** edge. It avoids the clinical coldness of typical SaaS products by using warm neutrals and high-contrast photography. The UI should evoke a sense of confidence and appetite, utilizing heavy whitespace to let food imagery lead. AI-driven features are distinguished not by heavy gradients, but by subtle, elegant "sparkle" iconography and refined badges to maintain a sophisticated atmosphere.

## Colors

The palette is anchored by a vibrant **Crave Red (#E23744)**, used strategically for primary actions and brand moments. 

- **Primary:** Crave Red is the focal point for buttons, active states, and critical brand identifiers.
- **Secondary:** Deep Charcoal (#2D2D2D) provides grounded contrast for primary text and iconography.
- **Tertiary:** Harvest Gold (#FFB800) is reserved for ratings, stars, and promotional highlights.
- **Neutral Surface:** Off-white (#F8F8F7) and Warm Gray (#E8E8E3) replace pure whites to create a softer, more inviting canvas that feels premium rather than sterile.
- **AI Accents:** Use a soft Indigo-to-Violet subtle tint (#F0F0FF) only as a background for AI explanation blocks to separate machine logic from editorial content.

## Typography

This design system uses a dual-font approach to balance personality with utility. 

**DM Sans** is used for headlines and display text. Its geometric yet soft terminals provide a friendly, modern character. For all functional text, body copy, and data-heavy labels, **Inter** is utilized for its exceptional legibility and systematic feel. 

High contrast is maintained by using Deep Charcoal (#2D2D2D) for headings and a slightly lighter slate for body text to reduce eye strain while ensuring accessibility compliance (WCAG AA).

## Layout & Spacing

The layout follows a **Fluid Grid** model with an 8px base scaling unit. 

- **Mobile:** 4-column layout with 16px side margins and 16px gutters.
- **Tablet:** 8-column layout with 32px side margins.
- **Desktop:** 12-column layout with a max-width of 1280px, centered in the viewport.

Vertical rhythm is maintained through consistent use of the `lg` (24px) spacing for section headers and `md` (16px) for internal component padding. Navigation bars and action sheets should use safe-area insets to ensure content is never obscured by hardware notches.

## Elevation & Depth

This design system utilizes **Tonal Layers** combined with **Ambient Shadows** to create a sense of organized physical space.

1.  **Level 0 (Base):** The Off-white (#F8F8F7) background.
2.  **Level 1 (Cards):** Pure white surfaces with a very soft, diffused shadow (0px 4px 20px, 4% opacity Charcoal) to suggest a subtle lift.
3.  **Level 2 (Modals/Dropdowns):** Elevated surfaces with a more pronounced shadow (0px 8px 32px, 8% opacity Charcoal) and a 1px soft gray border (#E8E8E3).

For AI explanation blocks, use a subtle 1px inset border rather than a drop shadow to indicate that the information is "embedded" within the restaurant card rather than floating above it.

## Shapes

The shape language is **Rounded**, reflecting the organic nature of food and hospitality. 

- **Standard Elements:** Buttons, input fields, and small cards use a 0.5rem (8px) corner radius.
- **Large Containers:** Main restaurant cards and bottom sheets use `rounded-xl` (1.5rem / 24px) for a softer, more modern aesthetic.
- **Interactive Pill:** Search bars and segmented controls should use a full pill shape (999px) to differentiate them from static content cards.

## Components

### Buttons & Controls
- **Primary Button:** Solid Crave Red with white text. High-contrast, 48px height for mobile tap targets.
- **Segmented Controls:** A pill-shaped track in Warm Gray with a white "floating" active segment.
- **Sliders:** 4px thickness for the track; the thumb is a 24px diameter white circle with a Level 1 shadow.

### Inputs & Selects
- **Searchable Selects:** Features a leading search icon and a clear trailing chevron. Active states use a 2px Crave Red border.
- **Input Fields:** Minimalist design with a 1px stroke (#E8E8E3) that thickens and colors on focus.

### Restaurant Cards
- **Structure:** Top-heavy with a high-resolution 16:9 image. Content follows with a bold DM Sans title and a secondary Harvest Gold rating badge.
- **AI Explanation Blocks:** Placed at the bottom of the card. Use a soft Lavender-White background (#F9F9FF) with a small "sparkle" icon. The text should be Inter Italic to denote the "suggestive" nature of the AI.

### Indicators
- **Badges:** Small, pill-shaped tags for "Trending," "Must Try," or "Sustainable." Use low-saturation background tints with high-saturation text for readability.