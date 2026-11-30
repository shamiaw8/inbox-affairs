# Kiss & Sell.

## Brand
Bad Intentions is a fictional beauty brand.

## Objective
Introduce a three-shade lip gloss collection and recover abandoned carts.

## Deliverables
- Responsive product launch email.
- Abandoned-cart reminder email.
- Interactive JavaScript storefront.
- Shopping cart with quantity and subtotal calculations.
- Simulated checkout and conditional lifecycle automation.

## Campaign logic
Entry: opted-in customer with an abandoned, nonempty cart.
Hour 1: personalized product reminder.
Hour 24: final reminder if no purchase.
Exit: purchase, loss of consent or completion.

## Technical implementation
HTML, CSS, JavaScript, DOM events, Map data structure,
integer-cent currency calculations and conditional logic.

## Measurement
Cart recovery rate = recovered carts / eligible abandoned carts.
Attributed revenue requires deduplicated conversion events
and a defined attribution window.

## QA
- Add and remove products.
- Verify quantities and subtotal.
- Prevent empty-cart checkout.
- Suppress opted-out customers.
- Suppress completed purchases.
- Verify early conversion exits.
- Verify no-purchase journey completion.
- Check responsive layout and keyboard navigation.

## Limitations
All products, transactions and revenue are fictional.
No payment processor, database or live marketing integration.
Cart state is temporary and resets on page reload.
The email templates use static creative; personalized product
content is demonstrated in the simulator.
Email-client rendering remains unverified.
