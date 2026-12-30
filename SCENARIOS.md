# SauceDemo functional scenarios

Run the shopper story in [GitHub issue #4](https://github.com/nikshith98/autonomous-ui-testing-agent/issues/4) from a fresh session at https://www.saucedemo.com/. Use the public demo credentials and checkout details in that issue. Each row continues from the preceding state.

| Issue AC | Action | Evidence required for a pass |
| --- | --- | --- |
| AC1 | Submit the empty login form. | Login form remains visible alongside the username-required error. |
| AC2 | Sign in as standard_user. | Products inventory displays the Backpack and Bike Light. |
| AC3 | Add the Backpack and Bike Light, then open the cart. | Both line items have quantity 1 and the cart badge reads 2. |
| AC4 | Remove the Bike Light once. | The Backpack remains, the Bike Light is absent from the cart and the badge reads 1. |
| AC5 | Open checkout and continue with all customer fields empty. | The information form remains visible with a first-name-required error. |
| AC6 | Enter Alex Tester and postal code 10001, then continue. | Overview lists only the Backpack and shows an item total of $29.99 before tax. |
| AC7 | Select Finish. | The completion page thanks the shopper and offers Back Home. |
