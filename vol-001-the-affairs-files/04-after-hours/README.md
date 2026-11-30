# After Hours.

## Overview
Independent stadium entertainment and omnichannel
marketing concept for a fictional live event.

## Objective
Support ticket acquisition, attendee preparation,
event engagement and post-event retention.

## Deliverables
- Responsive HTML announcement email.
- Interactive event communications simulator.
- Email, SMS and push notification copy.
- Ticket-status and channel-permission segmentation.

## Communication schedule
Day -14: acquisition or attendee engagement email.
Day -3: preparation email for ticket holders.
Day -1: SMS reminder for opted-in ticket holders.
Hour -2: push notification for opted-in ticket holders.
Post-event: feedback email for ticket holders.

## Technical implementation
HTML, CSS, JavaScript, arrays, object-based campaign
configuration, filtering and DOM manipulation.

## QA
- Non-ticket holder receives acquisition email at day -14.
- Ticket holder receives attendee email instead.
- Ticket holder receives SMS at day -1 with consent.
- Disabling SMS suppresses the SMS reminder.
- Ticket holder receives push at hour -2 with consent.
- Disabling push suppresses the notification.
- Non-ticket holders receive no attendee reminders.
- Post-event email requires ticket status and email consent.
- Verify mobile layout and keyboard navigation.

## Production requirements
Live ticketing and marketing platform integrations,
quiet hours, time-zone handling, consent synchronization,
event cancellation handling and deduplicated sends.

## Limitations
No real event, ticketing system or messaging integration.
No messages are sent. Timing is selected manually.
Only the announcement email is fully coded.
Other communications are copy previews.
No actual campaign performance is claimed.
Email-client rendering has not been verified.
