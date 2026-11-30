# Read Receipts.

## Objective
Analyze synthetic email campaign performance and demonstrate
data-driven marketing decision-making.

## Deliverables
- Responsive interactive analytics dashboard.
- Campaign-level CSV and JSON datasets.
- Dynamic campaign filters and weighted KPI calculations.
- Conversion funnel and revenue visualizations.
- Filtered CSV export.
- Interactive two-proportion A/B significance test.

## Technology
HTML, CSS, JavaScript, Python, CSV and JSON.

## Data dictionary
sent: total attempted email sends.
delivered: successful deliveries.
opens: unique recipients with recorded opens.
clicks: unique recipients with recorded clicks.
conversions: illustrative converted recipients.
revenue: illustrative attributed revenue in USD.
unsubscribes: recipients who unsubscribed.

The synthetic dataset assumes one delivered message per
recipient per campaign and nested funnel stages.

## Methodology
Aggregate rates use summed numerators and denominators.
A/B comparison uses a pooled two-proportion z-test,
two-sided alpha of 0.05, and expected-count checks.

## QA
- Verify all-campaign totals.
- Verify individual campaign filters.
- Verify weighted rates.
- Verify filtered CSV contents.
- Reject invalid A/B test inputs.
- Identify inconclusive experiments.
- Identify significant experiments.
- Check responsive layout and keyboard navigation.

## Limitations
All campaign metrics are synthetic.
Aggregated counts are not deduplicated across campaigns.
No live ESP, attribution or database integration.
Open tracking may be affected by privacy protections.
Revenue attribution does not establish incrementality.
A/B inference assumes randomized independent groups.
No adjustment for multiple comparisons or sequential testing.
