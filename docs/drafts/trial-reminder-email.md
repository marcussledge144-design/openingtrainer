# Trial reminder email (wording approved by Marcus, Dec 28, 2026)

Sent once, 3 days before the first charge, to the email used at checkout. Only for 7-day trials: Stripe already
sends its own reminder for longer ones (creator codes, 14 days). Not sent if the member has already canceled.
Trigger: Stripe's `customer.subscription.trial_will_end` event. Built into `stripe-webhook`; sent through Resend (domain already verified there). Needs the Supabase secret `RESEND_API_KEY`, and that event switched on in Stripe.

From: Marcus, ChessSplits <marcus@chesssplits.com>
Subject: Your ChessSplits trial ends on Monday, January 4

Hi,

Your free trial ends on Monday, January 4. Your card will then be charged $4, plus sales tax where it applies, and the same every month until you cancel.

Want to keep going? You don't need to do anything.

Not for you? Cancel by Sunday, January 3 and you won't be charged:

1. Open Manage plan: https://billing.stripe.com/p/login/6oU3cxezGgvx3N58Ai5ZC00
2. Sign in with this email address.
3. Choose Cancel plan.

You keep full access until the trial ends either way.

Any questions, just reply to this email.

Marcus, ChessSplits

## Yearly plan: the first paragraph changes to

Your free trial ends on Monday, January 4. Your card will then be charged $35, plus sales tax where it applies, and the same once a year until you turn off renewal.
