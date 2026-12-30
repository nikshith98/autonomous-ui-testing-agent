## User story
As a SauceDemo shopper, I want to sign in, update my cart and complete checkout for the items I keep.

## Test data
Use the public demo account standard_user with password secret_sauce. For checkout use Alex, Tester and postal code 10001. Run the criteria in order in the same browser session.

## Acceptance criteria
- AC1: Trying to log in with both fields empty displays a username-required error and keeps the login form visible.
- AC2: Signing in with the public demo account opens the Products inventory and shows Sauce Labs Backpack and Sauce Labs Bike Light.
- AC3: Adding both products and opening the cart shows one Backpack and one Bike Light and a cart badge of 2.
- AC4: Removing the Bike Light leaves one Backpack in the cart, the Bike Light absent and the cart badge at 1.
- AC5: Starting checkout and continuing with the information form empty displays a first-name-required error and keeps the form visible.
- AC6: Entering the supplied checkout details and continuing opens Checkout: Overview with only the Backpack and an item total of $29.99 before tax.
- AC7: Finishing checkout shows the order confirmation and the Back Home button.
