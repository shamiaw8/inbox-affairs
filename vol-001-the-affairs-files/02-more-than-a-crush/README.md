# More than a crush.

Independent soccer membership acquisition concept.

## Objective
Convert opted-in nonmembers into members.

## Deliverables
- Responsive table-based HTML email.
- Interactive JavaScript journey simulator.
- Conditional branching and personalization fallback.

## Journey specification
Entry: eligible opted-in nonmember.
Day 0: welcome email.
Day 2: membership benefits.
Day 5: final reminder.
Exit immediately after a detected purchase.
Suppress existing members and users without marketing consent.

Production requirements: recheck consent before each send,
deduplicate entries, apply account-wide frequency caps,
and connect purchase events to the marketing platform.

## Measurement
Primary KPI: purchases / eligible entrants.
Secondary KPIs: unique clicks / delivered emails,
unsubscribes / delivered emails, time to conversion.

## QA checklist
- Opted-out profile receives no emails.
- Existing member exits acquisition.
- Purchase after welcome suppresses remaining sends.
- Purchase after benefits suppresses reminder.
- Purchase after reminder exits acquisition.
- No purchase completes three-email sequence.
- Empty first name uses fallback.
- Responsive browser layout and keyboard navigation.

## Limitations
Independent concept, not commissioned work.
No live Iterable integration, real fan data, or actual results.
Email-client compatibility has not been verified.
Relative CTA links are intended for browser previews only.
