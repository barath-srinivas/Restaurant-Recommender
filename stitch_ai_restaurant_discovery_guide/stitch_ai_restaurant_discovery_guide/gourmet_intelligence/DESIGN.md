---
name: Gourmet Intelligence
colors:
  surface: '#faf9f7'
  surface-dim: '#dadad8'
  surface-bright: '#faf9f7'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f4f3f1'
  surface-container: '#efeeec'
  surface-container-high: '#e9e8e6'
  surface-container-highest: '#e3e2e0'
  on-surface: '#1a1c1b'
  on-surface-variant: '#5b403f'
  inverse-surface: '#2f3130'
  inverse-on-surface: '#f1f1ef'
  outline: '#8f6f6f'
  outline-variant: '#e3bebc'
  surface-tint: '#bb152f'
  primary: '#b7112d'
  on-primary: '#ffffff'
  primary-container: '#db3143'
  on-primary-container: '#fffbff'
  inverse-primary: '#ffb3b2'
  secondary: '#4648d4'
  on-secondary: '#ffffff'
  secondary-container: '#6063ee'
  on-secondary-container: '#fffbff'
  tertiary: '#006b25'
  on-tertiary: '#ffffff'
  tertiary-container: '#078732'
  on-tertiary-container: '#f7fff2'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#ffdad9'
  primary-fixed-dim: '#ffb3b2'
  on-primary-fixed: '#410008'
  on-primary-fixed-variant: '#92001f'
  secondary-fixed: '#e1e0ff'
  secondary-fixed-dim: '#c0c1ff'
  on-secondary-fixed: '#07006c'
  on-secondary-fixed-variant: '#2f2ebe'
  tertiary-fixed: '#8dfa96'
  tertiary-fixed-dim: '#71dd7c'
  on-tertiary-fixed: '#002106'
  on-tertiary-fixed-variant: '#00531b'
  background: '#faf9f7'
  on-background: '#1a1c1b'
  surface-variant: '#e3e2e0'
typography:
  display-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 40px
    fontWeight: '800'
    lineHeight: 48px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 24px
    fontWeight: '700'
    lineHeight: 32px
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-sm:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-caps:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '700'
    lineHeight: 16px
    letterSpacing: 0.05em
  rating-num:
    fontFamily: JetBrains Mono
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 16px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 4px
  xs: 8px
  sm: 12px
  md: 16px
  lg: 24px
  xl: 32px
  container-margin: 20px
  gutter: 16px
---

## Brand & Style
The brand personality is **warm, confident, and smart**. This design system bridges the gap between high-utility utility and high-end culinary editorial. It aims to evoke the feeling of a personal concierge who knows the city intimately—reliable and professional, yet passionate about food.

The visual style is **Corporate / Modern** with subtle **Glassmorphic** accents for AI-driven features. It leverages generous whitespace to let food photography shine, while maintaining a structured, high-density information architecture suitable for a data-heavy discovery tool.

## Colors
The palette is rooted in a sophisticated **Zomato Red (#E03546)**, which provides energy and appetite appeal. This is balanced by a **Cream/Soft Gray (#F8F7F5)** background that feels more premium and less sterile than pure white.

- **Primary:** Used for main actions, brand identity, and critical path highlights.
- **Secondary (AI Indigo):** A soft purple/blue used exclusively for AI-generated insights, gradients, and subtle glows.
- **Success/Rating:** A vibrant forest green used for positive ratings and "Open Now" indicators.
- **Warning/Price:** An amber/gold for pricing tiers and status warnings.
- **Neutral:** A range of warm grays to maintain the "Cream" aesthetic without sacrificing legibility.

## Typography
The system uses a tiered typographic approach:
- **Plus Jakarta Sans** provides a friendly yet bold personality for headlines and restaurant names.
- **Inter** ensures maximum legibility for descriptions and long-form AI explanations.
- **JetBrains Mono** is utilized for ratings, costs, and distance metrics to ensure tabular data aligns perfectly and feels "calculated" by the AI.

Headlines should use tight letter-spacing to feel modern and impactful. AI-generated text blocks should use `body-lg` to prioritize readability.

## Layout & Spacing
The layout follows a **Fluid Grid** model with a 12-column structure for desktop and a 4-column structure for mobile. 

- **Vertical Rhythm:** Built on a 4px baseline, with standard component heights following 8px increments.
- **Margins:** A generous 20px side margin on mobile prevents content from feeling cramped.
- **Hero Cards:** Featured AI recommendations should span the full width of the viewport minus margins, using an aspect ratio of 16:9 for imagery.
- **Reflow:** On tablet, restaurant lists transition from a single column to a 2-column masonry or grid layout to maximize screen real estate.

## Elevation & Depth
This design system uses **Tonal Layers** combined with **Ambient Shadows** to create a sense of hierarchy.

- **Level 0 (Background):** Soft Cream (#F8F7F5).
- **Level 1 (Cards):** Pure White (#FFFFFF) with a very soft, diffused shadow (0px 4px 20px rgba(0,0,0,0.04)).
- **Level 2 (AI Explanations):** A subtle backdrop blur (12px) with a faint 1px border using a gradient of the Secondary color at 10% opacity.
- **Level 3 (Modals/Popovers):** Higher contrast shadows to draw focus, with a dimming overlay on the layers below.

## Shapes
The shape language is consistently **Rounded**, reflecting the approachable and friendly nature of the brand.

- **Standard Elements:** Buttons, input fields, and small cards use a 12px radius (`rounded-md`).
- **Container Elements:** Featured cards and AI insight blocks use a 16px to 24px radius (`rounded-lg` or `rounded-xl`) to create a softer, more modern framing for photography.
- **Interactive Triggers:** Selection chips and tags use the **Pill** shape for clear tap targets and visual distinction from content blocks.

## Components
- **AI Reason Blocks:** Styled as "quote" blocks with a vertical gradient accent on the left edge. Use a soft Secondary Indigo background at 5% opacity.
- **Featured Hero Cards:** Should include a "Match Score" badge in the top right using the primary red or rating green, utilizing a glassmorphic background.
- **Segmented Controls:** Used for budget ($ / $$ / $$$). These should have a physical, tactile feel with a white sliding pill over a gray recessed track.
- **Star-Rating Sliders:** Use the Amber warning color for the active track to signify "value" and "quality."
- **Buttons:**
    - *Primary:* Solid Zomato Red with white text.
    - *AI Suggest:* Ghost button with a Secondary Indigo border and a subtle glow on hover.
- **Input Fields:** Large, 16px text, with a focus state that glows slightly in Secondary Indigo to signal AI assistance is ready.