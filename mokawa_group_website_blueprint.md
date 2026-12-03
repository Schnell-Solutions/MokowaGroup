# Mokawa Group — Website Restructuring & Redesign Blueprint

> **Purpose of This Document:** This specification serves as the single source of truth for building the redesigned `mokawagroup.com` web platform. It defines the company context, audience hierarchy, visual design system, reusable UI components, and exact section-by-section structure for every page.

---

## 1. Project Context & Company Overview

### About Mokawa Group
**Mokawa Group** is a Nairobi-based **asset-light hospitality management, master leasing, and property turnaround company** operating across Kenya and East Africa. 

Rather than developing real estate from scratch, Mokawa partners with existing hotel owners, real estate developers, family offices, and landlords of underperforming or newly constructed properties to transform those assets into profitable, professionally run hospitality businesses.

* **Core Business Lines:**
  1. **Master Hotel & Apartment Leasing:** Mokawa leases hotels, cottages, and apartment blocks directly from owners on fixed/guaranteed lease terms, assuming full operational control and P&L responsibility.
  2. **Third-Party Hotel Management:** Mokawa manages day-to-day operations (staffing, F&B, procurement, revenue management, OTA distribution, housekeeping, and financial reporting) on behalf of owners under a base + incentive management fee model.
  3. **Pre-Opening & Turnaround Advisory:** Feasibility studies, capex/renovation guidance, brand repositioning, and launch execution for new developments or distressed hospitality properties.
* **Active Regional Footprint & Asset Types:**
  * **Coastal Resorts:** *Silver Rock Boutique Resort* (Malindi)
  * **Upcountry & Nature Retreats:** *Paradise Farm Cottages* (Nyeri)
  * **Urban Serviced Residences:** Nairobi executive apartments & boutique city stays

### What We Are Building
We are building a **modern, institutional-grade corporate hospitality website** that replaces an outdated, generic template. The platform serves a two-sided business model with a deliberate **70% B2B / 30% B2C strategic hierarchy**:

* **Primary Audience (70% — B2B):** Property owners, real estate developers, and hospitality investors evaluating Mokawa to lease or manage their properties. They need proof of operational competence, clear deal structures, financial transparency, and a frictionless way to submit a property for assessment.
* **Secondary Audience (30% — B2C):** Domestic and international leisure travelers, corporate retreat planners, and event organizers looking to explore Mokawa’s properties and book stays directly. Showcasing properties with high editorial polish also serves as live proof to prospective landlords that Mokawa knows how to market and fill rooms.

### Critical Design Mandate (Anti-Template Rules)
* **No Generic AI Aesthetics:** Do **not** use purple/blue SaaS gradients, glowing drop-shadows, floating 3D blobs, generic icon-in-a-circle grids, or vague corporate buzzwords (*"elevating experiences," "unmatched solutions," "synergy"*).
* **Architectural & Editorial Restraint:** The design must feel like a bespoke architectural hospitality firm and institutional asset manager—relying on generous whitespace, strong typography, `1px` hairline borders, structured data tables, and authentic photography.

---

## 2. Audit Summary: Problems Solved by This Redesign

| Legacy Issue | Root Problem | Redesign Solution |
| :--- | :--- | :--- |
| **Audience Confusion** | Mixed B2B landlord pitches and B2C room promotions randomly on the same page. | Split-intent hero and top navigation that cleanly separate **Property Owners** from **Guests**. |
| **Vague Service Descriptions** | Listed leasing, management, and advisory without explaining deal mechanics or risk allocation. | Dedicated `/solutions` page with detailed breakdowns, a **Lease vs. Management Comparison Matrix**, and a 6-step onboarding timeline. |
| **Low Institutional Credibility** | Lacked operational metrics, governance details, and turnaround case studies. | Added metric proof bars, leadership & governance sections on `/about`, and structured turnaround case studies on `/insights`. |
| **Generic Contact Form** | Treated a KES 100M+ property owner inquiry identically to a single-night room question. | Segmented two-tab inquiry funnel on `/contact` tailored to **Property Owners** vs. **Guests & Events**. |
| **Generic Visual Identity** | Template layout with weak visual hierarchy and uninspiring typography. | Grounded Kenyan earth-and-slate palette (`#FAF8F5`, `#181614`, `#9A4B26`), editorial serif + clean sans pairing, and modular components. |

---

## 3. Information Architecture & Sitemap

```text
mokawagroup.com
├── /                          # Homepage (70% B2B Asset Performance / 30% B2C Portfolio Gateway)
├── /about                     # Company Thesis, Operating Principles, Leadership & Governance
├── /solutions                 # Partnership Models (Master Lease, Management, Advisory) + Matrix
├── /portfolio                 # Filterable Directory of Active Properties (Coastal, Upcountry, Urban)
├── /portfolio/[slug]          # Individual Property Case & Stay Page (B2C Booking + B2B Asset Story)
├── /insights                  # Turnaround Case Studies & Kenyan Hospitality Market Briefs
└── /contact                   # Segmented Lead Funnel (Tab 1: Submit Property | Tab 2: Guest/Event Inquiry)
```

---

## 4. Visual Direction & Design System Tokens

### Color Palette
Use semantic CSS variables/tokens across all components:

* **Background Primary (Warm Alabaster):** `#FAF8F5` — Main page canvas; warm, daylight-filled, architectural feel.
* **Background Surface (Crisp White):** `#FFFFFF` — Elevated cards, comparison tables, and form containers.
* **Background Dark / Anchor (Deep Espresso Charcoal):** `#181614` — Footer, high-contrast B2B CTA banners, primary headings.
* **Secondary Dark Surface (Forest Slate):** `#14211D` — Alternate dark editorial sections or property highlight bands.
* **Primary Brand Accent (Burnished Terracotta):** `#9A4B26` (Hover: `#7E3B1C`) — Primary CTAs (`Partner With Us`), active tabs, key highlights.
* **Secondary Accent (Muted Brass):** `#B08D57` — Eyebrow labels, subtle badges, secondary metadata highlights.
* **Text Primary:** `#181614` (on light) / `#FAF8F5` (on dark).
* **Text Secondary / Muted:** `#57534E` (Warm Stone Gray) — Body paragraphs, captions, table notes.
* **Border / Hairline Divider:** `#E5E0D8` — `1px solid` structural borders separating grid cells, cards, and metric strips.

### Typography
* **Display & Headings (`H1`, `H2`):** High-contrast editorial serif — e.g., `Cormorant Garamond` or `Playfair Display` (Weights: `500`, `600`, tight letter-spacing `-0.02em`, line-height `1.15`).
* **Subheadings, Body & UI (`H3`, `H4`, `p`, `button`):** Clean geometric/humanist sans-serif — e.g., `Plus Jakarta Sans` or `Inter` (Weights: `400`, `500`, `600`, line-height `1.6` for body).
* **Eyebrows, Badges & Financial Metrics:** Uppercase sans-serif (`12px` / `0.75rem`, letter-spacing `0.12em`, weight `600`) with `font-variant-numeric: tabular-nums` for numbers and comparison tables.

### Layout, Spacing & Elevation Rules
* **Container Width:** Max-width `1280px` (`max-w-7xl`) with generous horizontal padding (`24px` mobile, `48px` tablet, `64px` desktop).
* **Section Vertical Rhythm:** Generous vertical breathing room (`96px` to `128px` top/bottom padding on desktop; `64px` on mobile).
* **Borders Over Shadows:** Prefer `1px solid #E5E0D8` borders and subtle background tone shifts (`#FAF8F5` vs. `#FFFFFF`) instead of heavy drop shadows.
* **Image Aspect Ratios:** Enforce strict ratios across components (`16:10` for hero/editorial banners, `4:3` for property cards, `4:5` for portrait/architectural split blocks).

---

## 5. Global Navigation & Reusable Components

### 5.1 Global Header (Sticky)
* **Left:** Bespoke typographic wordmark `MOKAWA GROUP` (with subtle architectural monogram).
* **Center Links:** `Solutions` (`/solutions`), `Portfolio` (`/portfolio`), `About` (`/about`), `Insights` (`/insights`).
* **Right Actions:**
  * Secondary text link: `Book a Stay` (scrolls to portfolio or links to `/portfolio`).
  * Primary solid button (`#9A4B26`): `Partner With Us` (links to `/contact?tab=owner`).
* **Mobile UX:** Clean slide-over drawer menu + a persistent bottom sticky bar with two buttons: `Partner With Us` and `Book a Stay`.

### 5.2 Global Footer
* **Layout:** 4-column architectural grid on `#181614` (Deep Espresso Charcoal) background with `#FAF8F5` text.
* **Columns:**
  1. Brand summary + Nairobi office address + direct corporate email & phone.
  2. **For Property Owners:** Master Leasing, Third-Party Management, Turnaround Advisory, Submit a Property.
  3. **Our Properties:** Silver Rock Boutique Resort (Malindi), Paradise Farm Cottages (Nyeri), Nairobi Urban Stays, View All Portfolio.
  4. **Company:** About Mokawa, Owner Insights, Leadership & Governance, Careers, Privacy Policy.

### 5.3 Reusable UI Component Library
1. **`SectionHeader`**: Left-aligned (or centered where specified) block with tracked uppercase eyebrow (`#9A4B26` or `#B08D57`), editorial serif `H2`, and concise 2-line subtitle (`max-w-2xl`).
2. **`MetricStrip`**: 4-column horizontal bar separated by `1px solid #E5E0D8` vertical dividers, displaying bold metric values (`tabular-nums`) and concise descriptions.
3. **`PartnershipModelCard`**: Numbered architectural card (`01`, `02`, `03`) with `1px solid #E5E0D8` border, white `#FFFFFF` fill, model title, `"Best For"` pill tag, 3 concrete bullet deliverables, and a `Explore Model →` link.
4. **`PropertyCard`**: `4:3` image container with smooth scale transition on hover, location tag (`Malindi, Coast`, `Nyeri, Central`, `Nairobi`), property title, asset category & key count subtitle, 2-sentence description, and dual footer actions (`View Property` + `Book Direct`).
5. **`ComparisonMatrix`**: Responsive comparison table (desktop grid / mobile stacked cards) comparing **Master Lease** vs. **Third-Party Management** across key commercial dimensions.
6. **`SegmentedLeadForm`**: Interactive tab-controlled form switching cleanly between **Property Owners & Developers** and **Guests & Events**, complete with validation, clear expectations, and direct WhatsApp/phone fallback.

---

## 6. Page-by-Page & Section-by-Section Specifications

---

### Page 1: Homepage (`/`)
**Goal:** Establish institutional B2B authority within 5 seconds, route property owners and guests to their respective journeys, and prove operational capability through real Kenyan properties.

#### Section 1: Split-Intent Hero
* **Layout:** Asymmetric 2-column split (60% editorial copy left / 40% tall `4:5` architectural property image right) or full-bleed architectural hero with dark gradient scrim for crisp legibility.
* **Eyebrow:** `HOSPITALITY ASSET MANAGEMENT & LEASING — EAST AFRICA`
* **Headline (`H1`):** *"Turning East African Real Estate into High-Performing Hospitality Assets."*
* **Subheadline:** *"We lease, manage, and reposition hotels, resorts, and serviced apartments across Kenya—delivering predictable returns for property owners and disciplined hospitality for guests."*
* **CTAs:**
  * Primary Button: `Partner With Us` → `/contact?tab=owner`
  * Secondary Outline Button: `Explore Our Properties` → `/portfolio`

#### Section 2: Operational Footprint & Credibility Strip (`MetricStrip`)
* **Layout:** 4-column bordered strip directly below hero.
* **Items:**
  1. **`3 Key Markets`** — Urban Nairobi, Coastal Malindi & Upcountry Nyeri
  2. **`2 Flexible Models`** — Guaranteed Master Leases & Management Contracts
  3. **`360° Operations`** — Revenue, F&B, Staffing, Procurement & OTA Distribution
  4. **`Owner-First Reporting`** — Transparent Monthly P&L & Asset Performance Audits

#### Section 3: The Landlord Challenge & Mokawa Thesis
* **Layout:** 2-column editorial split (Left: Sticky `H2` + thesis statement; Right: 3 structured contrast blocks).
* **Headline (`H2`):** *"Building Real Estate Is One Business. Running a Profitable Hotel Is Another."*
* **Core Copy:** Address the exact reality facing Kenyan property developers and hotel owners: *Many well-built apartments, cottages, and boutique hotels underperform due to high staff turnover, heavy OTA commission leakage, uncontrolled F&B costs, and seasonal cash-flow swings. Mokawa steps in with centralized systems, trained leadership, and disciplined revenue management.*

#### Section 4: Core Engagement Models (`PartnershipModelCard` x3)
* **Eyebrow:** `PARTNERSHIP MODELS`
* **Headline (`H2`):** *"Tailored Structures for Every Ownership Goal"*
* **Cards:**
  * **`01` — Master Lease Agreements**
    * *Best For:* Owners seeking fixed, hands-off rental income.
    * *Highlights:* Guaranteed monthly/quarterly lease payments; Mokawa assumes full payroll, utilities, and operating risk; light brand and interior alignment included.
    * *Link:* `Explore Leasing Model →` (`/solutions#leasing`)
  * **`02` — Third-Party Hotel Management**
    * *Best For:* Owners who want to retain full profit upside without daily operational burden.
    * *Highlights:* End-to-end daily operations and staff leadership; dynamic pricing and direct booking optimization; transparent base + incentive fee tied to Gross Operating Profit.
    * *Link:* `Explore Management Model →` (`/solutions#management`)
  * **`03` — Pre-Opening & Turnaround Advisory**
    * *Best For:* New hospitality developments or distressed assets needing repositioning.
    * *Highlights:* Market feasibility and room-mix planning; kitchen, workflow, and SOP setup; pre-opening sales launch and staff recruitment.
    * *Link:* `Explore Advisory Services →` (`/solutions#advisory`)

#### Section 5: Featured Portfolio (`PropertyCard` x3)
* **Purpose:** Serve B2C travelers looking to book stays while proving Mokawa’s operational execution across diverse Kenyan markets to landlords.
* **Eyebrow:** `OPERATING PORTFOLIO`
* **Headline (`H2`):** *"Distinct Properties. One Operational Standard."*
* **Cards:**
  1. **Silver Rock Boutique Resort** — *Malindi, Kenyan Coast* — Intimate beachfront boutique resort combining coastal leisure, dining, and curated private escapes. (`View Property` | `Book Stay`)
  2. **Paradise Farm Cottages** — *Nyeri, Central Highlands* — Tranquil countryside cottages designed for weekend retreats, family getaways, and corporate offsites. (`View Property` | `Book Stay`)
  3. **Mokawa Urban Residences** — *Nairobi* — Furnished serviced apartments tailored for corporate executives, diplomatic stays, and extended business travel. (`View Property` | `Book Stay`)
* **Section Footer CTA:** `View Full Portfolio →` (`/portfolio`)

#### Section 6: The Mokawa Operational Edge
* **Layout:** 2x2 architectural grid with `1px` borders on `#FFFFFF` surface.
* **Eyebrow:** `HOW WE DRIVE RETURNS`
* **Headline (`H2`):** *"Operational Discipline Behind Every Asset"*
* **4 Pillars:**
  1. **Dynamic Revenue & Direct Distribution:** Reducing reliance on 15–20% OTA commissions by building corporate contracts, direct booking engines, and seasonal yield strategies.
  2. **Centralized Procurement & Cost Control:** Group-level supplier negotiations and strict F&B inventory controls that protect Gross Operating Profit (GOP).
  3. **Standardized Service & SOPs:** Rigorous staff training, housekeeping checklists, and guest experience protocols that drive repeat stays and strong review scores.
  4. **Institutional Financial Reporting:** Monthly owner packs detailing occupancy, ADR (Average Daily Rate), RevPAR, departmental expenses, and cash flow.

#### Section 7: High-Intent B2B Conversion Banner
* **Background:** `#181614` (Deep Espresso Charcoal) with `#FAF8F5` typography.
* **Headline (`H2`):** *"Own a Hotel, Resort, or Serviced Apartment Block?"*
* **Subcopy:** *"Schedule a confidential property evaluation with our partnerships team to explore a lease or management proposal."*
* **CTA:** Primary Terracotta Button (`#9A4B26`): `Request a Property Assessment` → `/contact?tab=owner`

---

### Page 2: About Mokawa (`/about`)
**Goal:** Build deep institutional confidence with property owners, investors, and partners.

1. **Page Hero:**
   * **Eyebrow:** `ABOUT MOKAWA GROUP`
   * **Headline (`H1`):** *"Bridging East African Real Estate and Disciplined Hospitality Operations."*
   * **Intro:** Concise narrative explaining why Mokawa was founded in Nairobi: to give local and regional property owners an institutional-grade operating partner capable of turning real estate into resilient hospitality cash flow.
2. **Mission, Vision & Operating Thesis (2-Column Editorial Block):**
   * **Our Mission:** To protect and compound asset value for property owners through transparent, data-driven hospitality management and reliable lease partnerships.
   * **Our Vision:** To become East Africa’s benchmark independent operator of boutique hotels, resorts, and serviced residences.
3. **Core Operating Principles (3-Column Bordered Grid — No Clichés):**
   * *01. Owner-Aligned Economics:* We manage expenses and pricing with the discipline of an owner, focusing on sustainable Gross Operating Profit rather than vanity revenue.
   * *02. Local Market Fluency, Global Standards:* Deep operational command of Kenyan labor laws, supply chains, domestic weekend travel, and international corporate demand.
   * *03. Radical Financial Transparency:* Clear contracts, auditable books, and consistent monthly reporting with zero hidden markups.
4. **Leadership & Governance:**
   * Clean portrait cards for Mokawa’s executive leadership team (highlighting backgrounds in hospitality operations, real estate finance, revenue management, and F&B).
   * Accompanying **Governance & Controls** callout detailing internal audit standards, SOP compliance, and owner reporting cadence.
5. **Hospitality Careers Callout:**
   * Brief band inviting General Managers, Executive Chefs, and Revenue Specialists to submit CVs—demonstrating Mokawa’s active talent pipeline to prospective landlords.

---

### Page 3: Partnership Models & Services (`/solutions`)
**Goal:** Give property owners full clarity on commercial structures, operational scope, and onboarding steps.

1. **Page Hero:**
   * **Eyebrow:** `PARTNERSHIP MODELS & SERVICES`
   * **Headline (`H1`):** *"Flexible Commercial Structures Aligned With Your Asset Strategy."*
   * **Intro:** Explain how Mokawa adapts to each owner’s appetite for risk, capital involvement, and cash-flow predictability.
2. **Detailed Service Section 01 — Master Lease Agreements (`#leasing`):**
   * **Overview:** How Mokawa steps in as the master tenant, paying fixed/guaranteed rent while assuming operational, staffing, and market risk.
   * **Ideal Asset Profile:** Boutique hotels (15–80 keys), serviced apartment blocks, and countryside cottages with strong structural bones.
   * **What’s Included:** Guaranteed rent schedule, full operational takeover, routine maintenance, staffing & payroll, sales & marketing.
3. **Detailed Service Section 02 — Third-Party Hotel Management (`#management`):**
   * **Overview:** Full-service operational management where the owner retains P&L ownership and upside while Mokawa runs daily operations under a performance-aligned fee structure.
   * **Operational Scope (6 Functional Areas):** Front Office & Guest Experience, Food & Beverage Operations, Revenue Management & OTA Distribution, Sales & Corporate Contracting, Human Resources & Training, Finance & Monthly Owner Reporting.
4. **Detailed Service Section 03 — Pre-Opening & Turnaround Advisory (`#advisory`):**
   * **Overview:** Technical and commercial advisory for developers building new properties or owners restructuring distressed assets prior to lease/management handover.
   * **Deliverables:** Feasibility & market positioning studies, FF&E / OS&E procurement advisory, SOP manual creation, pre-opening marketing, and soft-launch execution.
5. **Interactive Comparison Matrix (`ComparisonMatrix`):**
   * Columns: `Criteria` | `Master Lease Agreement` | `Third-Party Management`
   * Rows:
     * **Owner Income Structure:** Fixed guaranteed rent | Net operating profit (after management fees)
     * **Operational & Payroll Risk:** Assumed 100% by Mokawa | Held by Property Owner (managed by Mokawa)
     * **Upside Profit Participation:** Retained by Mokawa | Retained by Property Owner
     * **Working Capital & Opex:** Funded by Mokawa | Funded by Property Owner
     * **Fee Structure:** Fixed lease + optional revenue share | Base % of Gross Revenue + Incentive % of GOP
     * **Best Suited For:** Passive landlords seeking predictable yield | Investors seeking maximum long-term asset upside
6. **6-Step Onboarding & Transition Roadmap:**
   * Horizontal or stepped timeline: `01. Confidential Asset Audit` → `02. Feasibility & Financial Modeling` → `03. Commercial Term Sheet` → `04. Contract & Property Handover` → `05. Brand Alignment & Distribution Setup` → `06. Live Operations & Monthly Reporting`.
7. **Bottom CTA:** `Submit Your Property for Review` → `/contact?tab=owner`

---

### Page 4: Our Portfolio (`/portfolio`) & Property Detail (`/portfolio/[slug]`)
**Goal:** Provide a clean, filterable B2C stay showcase that simultaneously serves as live due diligence for B2B property owners.

#### Portfolio Directory (`/portfolio`)
1. **Page Hero & Category Filter Tabs:**
   * Filter pills: `All Properties` | `Coastal Resorts` | `Country & Nature Retreats` | `Urban Serviced Stays`
2. **Property Grid (`PropertyCard`):**
   * Displays active properties (*Silver Rock Boutique Resort*, *Paradise Farm Cottages*, *Nairobi Urban Residences*) with crisp photography, location tags, accommodation counts, and direct links.
3. **Pipeline & Expansion Note (B2B Strip):**
   * *"Actively expanding across Nairobi, Diani, Mombasa, Naivasha, and Nanyuki. Have a property that fits our portfolio? Let’s talk."* → `/contact?tab=owner`

#### Individual Property Template (`/portfolio/[slug]`)
1. **Property Hero & Quick-Fact Bar:**
   * High-resolution gallery hero, property name, location badge, key facts (Room Count, Dining, Event/Conference Capacity, Airport/SGR Transfer time), and sticky `Book Your Stay` CTA button (linking to direct booking engine or instant reservation modal).
2. **Dual Narrative — The Guest Experience & The Asset Story:**
   * **For Guests:** Architecture, atmosphere, dining, and local activities.
   * **Mokawa Operational Highlight:** Concise callout showing how Mokawa positions and operates the property (e.g., *full F&B repositioning, direct corporate sales, and year-round leisure programming*).
3. **Accommodation & Facilities Breakdown:**
   * Clean cards detailing room/cottage/apartment categories, sizes, key amenities, and meeting/event spaces.
4. **Curated Photo Gallery:**
   * Responsive masonry or uniform `4:3` editorial grid with lightbox preview.
5. **Location, Directions & Direct Reservations:**
   * Embedded map/coordinates, distance from key transport hubs, and direct reservation desk contact.

---

### Page 5: Owner Insights & Case Studies (`/insights`)
**Goal:** Establish thought leadership in Kenyan hospitality asset management and capture organic B2B search traffic.

1. **Page Hero:**
   * **Eyebrow:** `INSIGHTS & CASE STUDIES`
   * **Headline (`H1`):** *"Practical Intelligence for Hospitality Owners & Developers."*
2. **Featured Turnaround Case Study (Full-Width Editorial Card):**
   * Structured format: **Asset Profile** → **The Challenge** → **Mokawa Intervention** → **Measurable Outcome** (e.g., occupancy recovery, direct booking share growth, F&B cost ratio improvement).
3. **Market Briefs & Articles Grid:**
   * 3–4 substantive articles tailored to East African real estate owners:
     * *Why Newly Built Nairobi Apartment Blocks Struggle as DIY Short-Stay Units*
     * *Master Lease vs. Management Contract: Choosing the Right Structure in Kenya*
     * *How Coastal Boutique Hotels Can Stabilize Cash Flow During Shoulder Seasons*
     * *The Hidden Cost of Over-Reliance on OTAs for Independent Kenyan Hotels*

---

### Page 6: Contact & Property Submission (`/contact`)
**Goal:** Capture high-intent B2B and B2C inquiries cleanly without forcing both audiences through the same generic form.

1. **Page Hero:**
   * **Eyebrow:** `GET IN TOUCH`
   * **Headline (`H1`):** *"Start a Conversation With Mokawa Group."*
   * **Subcopy:** *"Select the inquiry path below so your request reaches the right team immediately."*
2. **Interactive Segmented Form (`SegmentedLeadForm`):**
   * **Tab 1 (Active by Default): `For Property Owners & Developers`**
     * *Fields:*
       * Full Name (`required`)
       * Role (`Select: Property Owner | Real Estate Developer | Asset Manager | Broker/Advisor`)
       * Email Address (`required`) & Phone / WhatsApp Number (`required`)
       * Property Name & Location / Town (`required`)
       * Asset Type (`Select: Hotel | Boutique Resort | Cottages / Lodge | Serviced Apartments | Under Construction / Land`)
       * Approximate Number of Rooms / Units (`number`)
       * Preferred Partnership Model (`Select: Master Lease | Third-Party Management | Pre-Opening / Turnaround Advisory | Open to Recommendation`)
       * Property Overview & Current Status (`textarea`)
     * *Submit CTA:* `Request Confidential Property Assessment`
     * *Reassurance Note:* *"All property submissions are treated with strict confidentiality. Our partnerships team responds within 1 business day."*
   * **Tab 2: `For Guests, Corporate Bookings & Events`**
     * *Fields:*
       * Full Name (`required`)
       * Email Address (`required`) & Phone Number (`required`)
       * Property of Interest (`Select: Silver Rock Boutique Resort (Malindi) | Paradise Farm Cottages (Nyeri) | Nairobi Urban Stays | Multiple / General`)
       * Inquiry Type (`Select: Room / Stay Reservation | Corporate Retreat / Conference | Wedding or Private Event | Media / General`)
       * Preferred Dates & Estimated Guest Count (`text`)
       * Message (`textarea`)
     * *Submit CTA:* `Send Reservation Inquiry`
3. **Corporate Office & Direct Channels Strip:**
   * **Nairobi Head Office:** Address, business hours, B2B Partnerships email (`partnerships@mokawagroup.com`), and Reservations email (`reservations@mokawagroup.com`).

---

## 7. Technical, UX & Performance Guidelines for Implementation

* **Responsive Mobile-First Engineering:** Every table (`ComparisonMatrix`), multi-column split, and navigation bar must collapse cleanly on mobile (`375px`+) without horizontal overflow.
* **Accessibility (WCAG AA):** Maintain high contrast ratios (`#181614` on `#FAF8F5` exceeds `14:1`; `#FAF8F5` on `#9A4B26` exceeds `5.5:1`), semantic HTML5 landmarks (`<header>`, `<main>`, `<section>`, `<article>`, `<footer>`), and proper ARIA labels on interactive tabs.
* **Performance & Media Handling:**
  * Use modern image formats (`WebP` / `AVIF`) with explicit `width` and `height` attributes to prevent Cumulative Layout Shift (CLS).
  * Lazy-load below-the-fold portfolio galleries while eager-loading the hero image.
* **SEO & Structured Data:**
  * Unique `<title>` and `<meta name="description">` per route tailored to B2B hospitality management keywords in Kenya/East Africa and B2C property names.
  * Include JSON-LD `Organization` schema on the homepage and `Hotel` / `LodgingBusiness` schema on individual `/portfolio/[slug]` pages.
* **Clean URL Query State on `/contact`:** Support `?tab=owner` and `?tab=guest` (plus optional `?property=silver-rock`) so CTAs across the entire site pre-select the exact right form tab and property automatically.